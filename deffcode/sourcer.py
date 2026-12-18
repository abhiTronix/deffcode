"""
===============================================
DeFFcode library source-code is deployed under the Apache 2.0 License:

Copyright (c) 2021 Abhishek Thakur(@abhiTronix) <abhi.una12@gmail.com>

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

   http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
===============================================
"""

# import required libraries
from __future__ import annotations

import copy
import json
import logging
import os
import platform
import re
import shutil
from fractions import Fraction
from typing import Any, Self

import numpy as np

from .ffhelper import (
    MAX_TIMEOUT_SUBPROCESS,
    check_sp_output,
    extract_device_n_demuxer,
    get_supported_demuxers,
    get_valid_ffmpeg_path,
    is_valid_image_seq,
    is_valid_url,
)

# import utils packages
from .utils import dict2Args, logger_handler, strip_url_credentials, validate_device_index
from .version import __version__

# define logger
logger = logging.getLogger("Sourcer")
logger.propagate = False
logger.addHandler(logger_handler())
logger.setLevel(logging.DEBUG)

# stream dispositions as FFmpeg prints them, named as in its `-dispositions` list
DISPOSITIONS = {
    "default",
    "dub",
    "original",
    "comment",
    "lyrics",
    "karaoke",
    "forced",
    "hearing_impaired",
    "visual_impaired",
    "clean_effects",
    "attached_pic",
    "timed_thumbnails",
    "non_diegetic",
    "captions",
    "descriptions",
    "metadata",
    "dependent",
    "still_image",
    "multilayer",
}


class Sourcer:
    """
    > Sourcer API acts as **Source Probing Utility** that unlike other FFmpeg Wrappers which mostly uses [`ffprobe`](https://ffmpeg.org/ffprobe.html) module,
    attempts to open the given Input Source directly with [**FFmpeg**](https://ffmpeg.org/) inside a [`subprocess`](https://docs.python.org/3/library/subprocess.html) pipe,
    and parses/probes the standard output(stdout) employing various pattern matching methods in order to recognize all the properties(metadata) of each
    media stream contained in it.

    Sourcer API primarily acts as a **backend for [FFdecoder API](../../reference/ffdecoder)** for gathering, processing, and validating
    all multimedia streams metadata available in the given Input Source. Sourcer shares this information with FFdecoder API which helps in
    formulating its default FFmpeg pipeline parameters for real-time video-frames generation.

    Sourcer API is design as a standalone **Metadata Extraction API** for easily parsing information from multimedia streams available in the
    given Input Source and returns it in either Human-readable _(JSON string)_ or Machine-readable _(Dictionary object)_ type with its
    [`retrieve_metadata()`](../sourcer/#deffcode.sourcer.Sourcer.retrieve_metadata) method.

    !!! info "All metadata attributes available with Sourcer API(On :fontawesome-brands-windows: Windows) are discussed [here ➶](../../recipes/basic/extract-video-metadata/#extracting-video-metadata-using-sourcer-api)."

    Furthermore, Sourcer's [`sourcer_params`](params/#sourcer_params) dictionary parameter can be used to define almost any FFmpeg parameter as well as alter internal API settings.

    !!! example "For usage examples, kindly refer our **[Basic Recipes :cake:](../../recipes/basic)** and **[Advanced Recipes :croissant:](../../recipes/advanced)**"

    !!! info "Sourcer API parameters are explained [here ➶](params/)"
    """

    def __init__(
        self,
        source: str | list[str],
        source_demuxer: str | list[str] | None = None,
        custom_ffmpeg: str = "",
        verbose: bool = False,
        **sourcer_params: Any,
    ) -> None:
        """
        This constructor method initializes the object state and attributes of the Sourcer Class.

        Parameters:
            source (str): defines the input(`-i`) source filename/URL/device-name/device-path.
            source_demuxer (str): specifies the demuxer(`-f`) for the input source.
            custom_ffmpeg (str): assigns the location of custom path/directory for custom FFmpeg executable.
            verbose (bool): enables/disables verbose.
            sourcer_params (dict): provides the flexibility to control supported internal and FFmpeg parameters.
        """
        # checks machine OS
        self.__machine_OS = platform.system()

        # define internal parameters
        self.__verbose_logs = (  # enable verbose if specified
            verbose if (verbose and isinstance(verbose, bool)) else False
        )
        # log current version for debugging
        self.__verbose_logs and logger.info("Running DeFFcode Version: {}".format(__version__))

        # handle metadata received
        self.__ffsp_output = None
        self.__ff_error = []  # FFmpeg's last output lines, for invalid source error

        # sanitize sourcer_params
        self.__sourcer_params = {
            str(k).strip(): (
                str(v).strip() if not isinstance(v, (dict, list, int, float, tuple)) else v
            )
            for k, v in sourcer_params.items()
        }

        # handle whether to force validate source
        self.__forcevalidatesource = self.__sourcer_params.pop("-force_validate_source", False)
        if not isinstance(self.__forcevalidatesource, bool):
            # reset improper values
            self.__forcevalidatesource = False

        # sanitize externally accessible parameters and setup list mapping
        self.__is_multi = isinstance(source, list)
        self.__source_list = source if self.__is_multi else [source]

        # validate source list early so downstream errors stay coherent
        if self.__is_multi and not self.__source_list:
            raise ValueError("Input `source` list is empty!")

        # handle user defined ffmpeg pre-headers(parameters such as `-re`) parameters (must be a list)
        _prefixes = self.__sourcer_params.pop("-ffprefixes", [])
        if not isinstance(_prefixes, list):
            # log it
            logger.warning(
                "Discarding invalid `-ffprefixes` value of wrong type `{}`!".format(
                    type(_prefixes).__name__
                )
            )
            # reset improper values
            _prefixes = []

        if self.__is_multi:
            # multi-input requires per-source list-of-lists with matching length
            # to keep prefix routing unambiguous; flat lists are rejected.
            if _prefixes:
                if not all(isinstance(p, list) for p in _prefixes):
                    raise ValueError(
                        "Multi-input `-ffprefixes` must be a list of per-input lists "
                        "(e.g. `[['-re'], ['-stream_loop', '-1']]`). "
                        "Flat lists are ambiguous in multi-input mode."
                    )
                if len(_prefixes) != len(self.__source_list):
                    raise ValueError(
                        "`-ffprefixes` length ({}) must match `source` list length ({})!".format(
                            len(_prefixes), len(self.__source_list)
                        )
                    )
                self.__ffmpeg_prefixes_list = _prefixes
                self.__ffmpeg_prefixes = _prefixes[0]
            else:
                self.__ffmpeg_prefixes_list = [[] for _ in self.__source_list]
                self.__ffmpeg_prefixes = []
        else:
            # single-input keeps the original flat-list contract; nested lists are
            # only meaningful in multi-input mode, so reject them with a warning.
            if any(isinstance(p, list) for p in _prefixes):
                logger.warning(
                    "Nested lists in `-ffprefixes` are only supported for multi-input sources. Discarding!"
                )
                _prefixes = []
            self.__ffmpeg_prefixes = _prefixes
            self.__ffmpeg_prefixes_list = [_prefixes]

        # handle source_demuxer list mapping
        if self.__is_multi:
            if isinstance(source_demuxer, list):
                if len(source_demuxer) != len(self.__source_list):
                    raise ValueError(
                        "`source_demuxer` length ({}) must match `source` list length ({})!".format(
                            len(source_demuxer), len(self.__source_list)
                        )
                    )
                self.__source_demuxer_list = source_demuxer
            else:
                self.__source_demuxer_list = [source_demuxer] * len(self.__source_list)
        else:
            self.__source_demuxer_list = [source_demuxer]

        # initialize per-source metadata buffer so retrieve_metadata can be
        # called safely (e.g. via the recursive primary probe in probe_stream)
        # without polluting the result with stale `sources` keys.
        self.__multi_source_metadata: list[Any] = []

        # discard deprecated FFmpeg download path, as FFmpeg is no longer auto-downloaded on Windows
        if self.__sourcer_params.pop("-ffmpeg_download_path", ""):
            logger.warning(
                "`-ffmpeg_download_path` is deprecated and ignored since v0.3.1, as FFmpeg is no longer auto-downloaded on Windows. Install FFmpeg on system `PATH`, or use `custom_ffmpeg` parameter instead!"
            )

        # validate the FFmpeg assets and return location
        self.__ffmpeg = get_valid_ffmpeg_path(
            str(custom_ffmpeg),
            self.__machine_OS == "Windows",
            verbose=self.__verbose_logs,
        )

        # check if valid FFmpeg path returned
        if self.__ffmpeg:
            self.__verbose_logs and logger.debug(
                "Found valid FFmpeg executable: `{}`.".format(self.__ffmpeg)
            )
        else:
            # else raise error
            raise RuntimeError(
                "[DeFFcode:ERROR] :: Failed to find FFmpeg assets on this system. Kindly install FFmpeg on system `PATH`, or provide a valid custom FFmpeg binary path via `custom_ffmpeg` parameter. See: https://abhitronix.github.io/deffcode/latest/installation/ffmpeg_install/"
            )

        # sanitize externally accessible parameters and assign them
        # Use primary index 0 for fallback properties validation
        if not self.__source_list:
            raise ValueError("Input `source` parameter is empty!")
        source = self.__source_list[0]
        source_demuxer = self.__source_demuxer_list[0]

        # handles source demuxer
        if source is None:
            # first check if source value is empty
            # raise error if true
            raise ValueError("Input `source` parameter is empty!")
        elif isinstance(source_demuxer, str):
            # assign if valid demuxer value
            self.__source_demuxer = source_demuxer.strip().lower()
            # assign if valid demuxer value
            assert self.__source_demuxer != "auto" or validate_device_index(source), (
                "Invalid `source_demuxer='auto'` value detected with source: `{}`. Aborting!".format(
                    source
                )
            )
        else:
            # otherwise find valid default source demuxer value
            # enforce "auto" if valid index device
            self.__source_demuxer = "auto" if validate_device_index(source) else None
            # log if not valid index device and invalid type
            self.__verbose_logs and self.__source_demuxer not in [
                "auto",
                None,
            ] and logger.warning(
                "Discarding invalid `source_demuxer` parameter value of wrong type: `{}`".format(
                    type(source_demuxer).__name__
                )
            )
            # log if not valid index device and invalid type
            self.__verbose_logs and self.__source_demuxer == "auto" and logger.critical(
                "Given source `{}` is a valid device index. Enforcing 'auto' demuxer.".format(
                    source
                )
            )

        # handles source stream
        self.__source = source

        # creates shallow copy for further usage #TODO
        self.__source_org = copy.copy(self.__source)
        self.__source_demuxer_org = copy.copy(self.__source_demuxer)

        # handles all extracted devices names/paths list
        # when source_demuxer = "auto"
        self.__extracted_devices_list: list[Any] = []

        # various source stream params
        self.__default_video_resolution = ""  # handles stream resolution
        self.__default_video_orientation = ""  # handles stream's video orientation
        self.__default_video_framerate = ""  # handles stream framerate
        self.__default_video_bitrate = ""  # handles stream's video bitrate
        self.__default_video_pixfmt = ""  # handles stream's video pixfmt
        self.__default_video_decoder = ""  # handles stream's video decoder
        self.__default_video_profile = ""  # handles stream's video codec profile
        self.__default_video_field_order = ""  # handles stream's field order (interlacing)
        self.__default_video_sar = ""  # handles stream's sample aspect ratio
        self.__default_video_dar = ""  # handles stream's display aspect ratio
        self.__default_video_color = {}  # handles stream's color range/space/primaries/transfer
        self.__default_source_start = 0.0  # handles stream's start time
        self.__default_source_duration = ""  # handles stream's video duration
        self.__approx_video_nframes = ""  # handles approx stream frame number
        self.__default_audio_bitrate = ""  # handles stream's audio bitrate
        self.__default_audio_samplerate = ""  # handles stream's audio samplerate
        self.__default_audio_channel_layout = ""  # handles stream's audio channel layout
        self.__default_audio_sample_fmt = ""  # handles stream's audio sample format
        self.__default_source_bitrate = ""  # handles container's overall bitrate
        self.__source_tags: dict[str, str] = {}  # handles container's metadata tags
        self.__source_chapters: list[dict[str, Any]] = []  # handles chapters
        self.__source_programs: list[dict[str, Any]] = []  # handles programs
        self.__source_streams: list[dict[str, Any]] = []  # handles all streams' properties

        # handle various stream flags
        self.__contains_video = False  # contains video
        self.__video_streams = 0  # number of embedded video streams
        self.__video_attached_pics = []  # per-type indexes of attached pictures
        self.__audio_streams = 0  # number of embedded audio streams
        self.__contains_audio = False  # contains audio
        self.__contains_images = False  # contains image-sequence

        # handles output parameters through filters
        self.__metadata_output = None  # handles output stream metadata
        self.__output_frames_resolution = ""  # handles output stream resolution
        self.__output_framerate = ""  # handles output stream framerate
        self.__output_frames_pixfmt = ""  # handles output frame pixel format
        self.__output_orientation = ""  # handles output frame orientation

        # check whether metadata probed or not?
        self.__metadata_probed = False

    def probe_stream(self, default_stream_indexes: list[int] | tuple[int, int] = (0, 0)) -> Self:
        """
        This method Parses/Probes FFmpeg `subprocess` pipe's Standard Output for given input source and Populates the information in private class variables.

        Parameters:
            default_stream_indexes (list, tuple): selects specific video and audio stream index in case of multiple ones. Value can be of format: `(int,int)`. For example `(0,1)` is ("0th video stream", "1st audio stream"). Indexes are per stream type (same as FFmpeg's `0:v:N`/`0:a:N` specifiers), not the absolute `Stream #0:N`. Out-of-range values fall back to stream `0` with a warning. Stream `0` may be cover art (e.g. `udta` before `trak` in MP4); pick a real video index from `source_video_attached_pics` metadata then.

        **Returns:** Reference to the instance object.
        """
        assert (
            isinstance(default_stream_indexes, (list, tuple))
            and len(default_stream_indexes) == 2
            and all(isinstance(x, int) for x in default_stream_indexes)
        ), "Invalid default_stream_indexes value!"
        # probe extra inputs first via independent single-source Sourcers, so
        # their resolved source/demuxer (e.g. camera index -> device) can be
        # reused by the combined filtergraph probe below.
        extra_metadata = []
        if self.__is_multi:
            for idx in range(1, len(self.__source_list)):
                _src = self.__source_list[idx]
                _demux = self.__source_demuxer_list[idx]
                _prefixes = self.__ffmpeg_prefixes_list[idx]
                _params = self.__sourcer_params.copy()
                _params["-ffprefixes"] = _prefixes
                # output routing references all inputs; meaningless per-source
                for _key in ("-vf", "-filter_complex", "-map", "-clones"):
                    _params.pop(_key, None)
                # Resolve to an absolute path: on Unix `self.__ffmpeg` may be
                # the bare command "ffmpeg" found via PATH, which the nested
                # `get_valid_ffmpeg_path()` would reject as "not a file".
                _custom_ffmpeg = (
                    self.__ffmpeg
                    if self.__ffmpeg and os.path.isfile(self.__ffmpeg)
                    else (shutil.which(self.__ffmpeg) or "")
                )
                _s = Sourcer(
                    _src,
                    source_demuxer=_demux,
                    custom_ffmpeg=_custom_ffmpeg,
                    verbose=self.__verbose_logs,
                    **_params,
                )
                _s.probe_stream(default_stream_indexes)
                extra_metadata.append(_s.retrieve_metadata(force_retrieve_missing=True))
        self.__resolved_extra_inputs = [
            (m[0]["source"], m[0].get("source_demuxer")) for m in extra_metadata
        ]
        # validate source and extract metadata
        self.__ffsp_output = self.__parse_banner(
            self.__validate_source(
                self.__source,
                source_demuxer=self.__source_demuxer,
                forced_validate=(
                    self.__forcevalidatesource if self.__source_demuxer is None else True
                ),
            )
        )
        # count streams; warn on out-of-range indexes (extractors fall back to stream 0)
        videos, audios = (
            [s for s in self.__source_streams if s["type"] == kind] for kind in ("video", "audio")
        )
        for kind, streams, index in zip(
            ("video", "audio"), (videos, audios), default_stream_indexes, strict=True
        ):
            if streams and not 0 <= index < len(streams):
                logger.warning(
                    "Invalid {} stream index `{}` ({} available). Falling back to stream 0.".format(
                        kind, index, len(streams)
                    )
                )
        self.__video_streams, self.__audio_streams = len(videos), len(audios)
        # cover art / thumbnails are single still images, not video
        self.__video_attached_pics = [
            i for i, s in enumerate(videos) if "attached_pic" in s["disposition"]
        ]
        selected = default_stream_indexes[0]
        selected = selected if 0 <= selected < self.__video_streams else 0
        self.__default_video_profile = videos[selected]["profile"] if videos else ""
        # parse resolution and framerate
        video_rfparams = self.__extract_resolution_framerate(
            default_stream=default_stream_indexes[0]
        )
        if video_rfparams:
            self.__default_video_resolution = video_rfparams["resolution"]
            self.__default_video_framerate = video_rfparams["framerate"]
            self.__default_video_orientation = video_rfparams["orientation"]

        # parse output parameters through filters (if available)
        if self.__metadata_output is not None:
            # parse output resolution and framerate (primary output is always first,
            # input stream index doesn't apply to it)
            out_video_rfparams = self.__extract_resolution_framerate(
                default_stream=0, extract_output=True
            )
            if out_video_rfparams:
                self.__output_frames_resolution = out_video_rfparams["resolution"]
                self.__output_framerate = out_video_rfparams["framerate"]
                self.__output_orientation = out_video_rfparams["orientation"]
            # parse output pixel-format
            self.__output_frames_pixfmt = self.__extract_video_pixfmt(
                default_stream=0, extract_output=True
            )

        # parse pixel-format
        self.__default_video_pixfmt = self.__extract_video_pixfmt(
            default_stream=default_stream_indexes[0]
        )

        # parse sample/display aspect ratio and color properties
        video_props = self.__extract_video_sar_nd_color(default_stream=default_stream_indexes[0])
        if video_props:
            self.__default_video_sar = video_props.pop("sar")
            self.__default_video_field_order = video_props.pop("field_order")
            self.__default_video_color = video_props
            if self.__default_video_resolution:
                w, h = self.__default_video_resolution
                dar = Fraction(w * self.__default_video_sar[0], h * self.__default_video_sar[1])
                self.__default_video_dar = [dar.numerator, dar.denominator]

        # parse video decoder
        self.__default_video_decoder = self.__extract_video_decoder(
            default_stream=default_stream_indexes[0]
        )
        # parse rest of metadata
        if not self.__contains_images:
            # parse video bitrate
            self.__default_video_bitrate = self.__extract_video_bitrate(
                default_stream=default_stream_indexes[0]
            )
            # parse audio bitrate and samplerate
            audio_params = self.__extract_audio_bitrate_nd_samplerate(
                default_stream=default_stream_indexes[1]
            )
            if audio_params:
                self.__default_audio_bitrate = audio_params["bitrate"]
                self.__default_audio_samplerate = audio_params["samplerate"]
                self.__default_audio_channel_layout = audio_params["channel_layout"]
                self.__default_audio_sample_fmt = audio_params["sample_fmt"]
            # parse video duration
            self.__default_source_duration = self.__extract_duration()
            # parse start time (Duration may or may not include it, depending on demuxer)
            start = re.search(r"Duration:.*?start:\s(-?\d+(?:\.\d+)?)", self.__ffsp_output)
            self.__default_source_start = float(start[1]) if start else 0.0
            # parse container bitrate (streams in Matroska, MPEG-TS, etc. often have none)
            bitrate = re.search(r"Duration:.*?bitrate:\s(\d+)\s([kM])b/s", self.__ffsp_output)
            self.__default_source_bitrate = "{}{}".format(*bitrate.groups()) if bitrate else ""
            # calculate all flags
            self.__contains_video = bool(
                self.__default_video_bitrate
                or (self.__default_video_framerate and self.__default_video_resolution)
                # selected cover art has no usable metadata, but real video streams exist
                or (
                    selected in self.__video_attached_pics
                    and len(self.__video_attached_pics) < self.__video_streams
                )
            )
            self.__contains_audio = bool(
                self.__default_audio_bitrate or self.__default_audio_samplerate
            )
            if not (self.__contains_video or self.__contains_audio):
                raise ValueError(
                    "Invalid source with no decodable audio or video stream provided. Aborting!{}".format(
                        " FFmpeg says: {}".format(" ".join(self.__ff_error))
                        if self.__ff_error
                        else ""
                    )
                )
        # calculate approximate number of video frame
        if self.__default_video_framerate and self.__default_source_duration:
            self.__approx_video_nframes = np.rint(
                self.__default_video_framerate * self.__default_source_duration
            ).astype(int, casting="unsafe")

        # signal metadata has been probed
        self.__metadata_probed = True

        if self.__is_multi:
            # collect per-source metadata for the `sources` key. The primary
            # source's flat metadata is captured first via retrieve_metadata;
            # the guard inside retrieve_metadata (checks for non-empty
            # __multi_source_metadata) prevents `sources: []` self-pollution.
            self.__multi_source_metadata.append(self.retrieve_metadata(force_retrieve_missing=True))
            self.__multi_source_metadata.extend(extra_metadata)

        # return reference to the instance object.
        return self

    def retrieve_metadata(
        self, pretty_json: bool = False, force_retrieve_missing: bool = False
    ) -> dict[str, Any] | str | tuple[dict[str, Any] | str, dict[str, Any] | str]:
        """
        This method returns Parsed/Probed Metadata of the given source.

        Parameters:
            pretty_json (bool): whether to return metadata as JSON string(if `True`) or Dictionary(if `False`) type?
            force_retrieve_missing (bool): whether to also return metadata missing in current Pipeline. This method returns `(metadata, metadata_missing)` tuple if `force_retrieve_missing=True` instead of `metadata`.

        **Returns:** `metadata` or `(metadata, metadata_missing)`, formatted as JSON string or python dictionary.
        """
        # check if metadata has been probed or not
        assert self.__metadata_probed, (
            "Source Metadata not been probed yet! Check if you called `probe_stream()` method."
        )
        # log it
        self.__verbose_logs and logger.debug("Extracting Metadata...")
        # create metadata dictionary from information populated in private class variables
        metadata = {
            "ffmpeg_binary_path": self.__ffmpeg,
            "source": self.__source,
        }
        metadata_missing = {}
        # Only either `source_demuxer` or `source_extension` attribute can be
        # present in metadata.
        if self.__source_demuxer is None:
            metadata.update({"source_extension": os.path.splitext(self.__source)[-1]})
            # update missing
            force_retrieve_missing and metadata_missing.update({"source_demuxer": ""})
        else:
            metadata.update({"source_demuxer": self.__source_demuxer})
            # update missing
            force_retrieve_missing and metadata_missing.update({"source_extension": ""})
        # add source video metadata properties
        metadata.update(
            {
                "source_video_resolution": self.__default_video_resolution,
                "source_video_pixfmt": self.__default_video_pixfmt,
                "source_video_framerate": self.__default_video_framerate,
                "source_video_orientation": self.__default_video_orientation,
                "source_video_decoder": self.__default_video_decoder,
                "source_video_profile": self.__default_video_profile,
                "source_video_sar": self.__default_video_sar,
                "source_video_dar": self.__default_video_dar,
                **{
                    "source_video_color_" + k: self.__default_video_color.get(k, "")
                    for k in ("range", "space", "primaries", "transfer")
                },
                "source_video_field_order": self.__default_video_field_order,
                "source_duration_sec": self.__default_source_duration,
                "source_start_sec": self.__default_source_start,
                "approx_video_nframes": (
                    int(self.__approx_video_nframes)
                    if self.__approx_video_nframes
                    and not any(
                        "loop" in x for x in self.__ffmpeg_prefixes
                    )  # check if any loops in prefix
                    and not any(
                        "loop" in x for x in dict2Args(self.__sourcer_params)
                    )  # check if any loops in filters
                    else None
                ),
                "source_bitrate": self.__default_source_bitrate,
                "source_video_bitrate": self.__default_video_bitrate,
                "source_audio_bitrate": self.__default_audio_bitrate,
                "source_audio_samplerate": self.__default_audio_samplerate,
                "source_audio_channel_layout": self.__default_audio_channel_layout,
                "source_audio_sample_fmt": self.__default_audio_sample_fmt,
                "source_has_video": self.__contains_video,
                "source_video_streams": self.__video_streams,
                "source_video_attached_pics": self.__video_attached_pics,
                "source_has_audio": self.__contains_audio,
                "source_audio_streams": self.__audio_streams,
                "source_has_image_sequence": self.__contains_images,
                "source_tags": self.__source_tags,
                "source_chapters": self.__source_chapters,
                "source_programs": self.__source_programs,
                "source_streams": self.__source_streams,
            }
        )
        # add output metadata properties (if available)
        if self.__metadata_output is not None:
            metadata.update(
                {
                    "output_frames_resolution": self.__output_frames_resolution,
                    "output_frames_pixfmt": self.__output_frames_pixfmt,
                    "output_framerate": self.__output_framerate,
                    "output_orientation": self.__output_orientation,
                }
            )
        else:
            # since output stream metadata properties are only available when additional
            # FFmpeg parameters(such as filters) are defined manually, thereby missing
            # output stream properties are handled by assigning them counterpart source
            # stream metadata property values
            force_retrieve_missing and metadata_missing.update(
                {
                    "output_frames_resolution": self.__default_video_resolution,
                    "output_frames_pixfmt": self.__default_video_pixfmt,
                    "output_framerate": self.__default_video_framerate,
                    "output_orientation": self.__default_video_orientation,
                }
            )

        # Only emit the `sources` key after per-source metadata is populated.
        # probe_stream() calls retrieve_metadata() once for the primary input
        # *before* populating __multi_source_metadata; without this guard the
        # primary's per-source dict would carry a stray empty `sources: []`
        # field that pollutes metadata["sources"][0].
        if self.__is_multi and self.__multi_source_metadata:
            metadata["sources"] = [m[0] for m in self.__multi_source_metadata]
            force_retrieve_missing and metadata_missing.update(
                {"sources": [m[1] for m in self.__multi_source_metadata]}
            )

        # log it
        self.__verbose_logs and logger.debug("Metadata Extraction completed successfully!")
        # parse as JSON string(`json.dumps`), if defined
        metadata = json.dumps(metadata, indent=2) if pretty_json else metadata
        metadata_missing = (
            json.dumps(metadata_missing, indent=2) if pretty_json else metadata_missing
        )
        # return `metadata` or `(metadata, metadata_missing)`
        return metadata if not force_retrieve_missing else (metadata, metadata_missing)

    @property
    def enumerate_devices(self) -> dict[int, Any]:
        """
        A property object that enumerate all probed Camera Devices connected to your system names
        along with their respective "device indexes" or "camera indexes" as python dictionary.

        **Returns:** Probed Camera Devices as python dictionary.
        """
        # check if metadata has been probed or not
        assert self.__metadata_probed, (
            "Source Metadata not been probed yet! Check if you called `probe_stream()` method."
        )

        # log if specified
        self.__verbose_logs and logger.debug("Enumerating all probed Camera Devices.")

        # return probed Camera Devices as python dictionary.
        return dict(enumerate(self.__extracted_devices_list))

    def __validate_source(
        self,
        source: str,
        source_demuxer: str | None = None,
        forced_validate: bool = False,
    ) -> str:
        """
        This Internal method validates source and extracts its metadata.

        Parameters:
            source_demuxer(str): specifies the demuxer(`-f`) for the input source.
            forced_validate (bool): whether to skip validation tests or not?

        **Returns:** `True` if passed tests else `False`.
        """
        # validate source demuxer(if defined)
        if source_demuxer is not None:
            # check if "auto" demuxer is specified
            if source_demuxer == "auto":
                # integerise source to get index
                index = int(source)
                # extract devices list and actual demuxer value
                (
                    self.__extracted_devices_list,
                    source_demuxer,
                ) = extract_device_n_demuxer(
                    self.__ffmpeg,
                    machine_OS=self.__machine_OS,
                    verbose=self.__verbose_logs,
                )
                # valid indexes range
                valid_indexes = list(
                    range(
                        -len(self.__extracted_devices_list),
                        len(self.__extracted_devices_list),
                    )
                )
                # check index is within valid range
                if self.__extracted_devices_list and index in valid_indexes:
                    # overwrite actual source device name/path/index
                    if self.__machine_OS == "Windows":
                        # Windows OS requires "video=" suffix
                        self.__source = source = "video={}".format(
                            self.__extracted_devices_list[index]
                        )
                    elif self.__machine_OS == "Darwin":
                        # Darwin OS requires only device indexes
                        self.__source = source = (
                            str(index)
                            if index >= 0
                            else str(len(self.__extracted_devices_list) + index)
                        )
                    else:
                        # Linux OS require /dev/video format
                        self.__source = source = next(
                            iter(self.__extracted_devices_list[index].keys())
                        )
                    # overwrite source_demuxer global variable
                    self.__source_demuxer = source_demuxer
                    self.__verbose_logs and logger.debug(
                        "Successfully configured device `{}` at index `{}` with demuxer `{}`.".format(
                            (
                                self.__extracted_devices_list[index]
                                if self.__machine_OS != "Linux"
                                else next(iter(self.__extracted_devices_list[index].values()))[0]
                            ),
                            (index if index >= 0 else len(self.__extracted_devices_list) + index),
                            self.__source_demuxer,
                        )
                    )
                else:
                    # raise error otherwise
                    raise ValueError(
                        "Given source `{}` is not a valid device index. Possible values index values can be: {}".format(
                            source,
                            ",".join(f"{x}" for x in valid_indexes),
                        )
                    )
            # otherwise validate against supported demuxers
            elif source_demuxer not in get_supported_demuxers(self.__ffmpeg):
                # raise if fails
                raise ValueError(
                    "Installed FFmpeg failed to recognize `{}` demuxer. Check `source_demuxer` parameter value again!".format(
                        source_demuxer
                    )
                )
            else:
                pass

        # assert if valid source
        assert source and isinstance(source, str), "Input `source` parameter is of invalid type!"

        # Differentiate input
        if forced_validate:
            source_demuxer is None and logger.critical(
                "Forcefully passing validation test for given source!"
            )
            self.__source = source
        elif os.path.isfile(source):
            # FFmpeg demuxers (e.g. dash) can't resolve relative manifest paths
            self.__source = source = os.path.abspath(source)
        elif is_valid_image_seq(self.__ffmpeg, source=source, verbose=self.__verbose_logs):
            self.__source = source
            self.__contains_images = True
        elif is_valid_url(self.__ffmpeg, url=source, verbose=self.__verbose_logs):
            self.__source = source
        else:
            logger.error("`source` value is unusable or unsupported!")
            # discard the value otherwise
            raise ValueError("Input source is invalid. Aborting!")
        # format command
        if self.__sourcer_params:
            # handle additional params separately
            meta_cmd = (
                [self.__ffmpeg]
                + (["-hide_banner"] if not self.__verbose_logs else [])
                + ["-t", "0.0001"]
                + self.__ffmpeg_prefixes
                + (["-f", source_demuxer] if source_demuxer else [])
                + ["-i", source]
                # multi-input filtergraphs reference every input (e.g. `[1:v]`),
                # so the probe must ingest all of them to resolve output metadata.
                + [
                    arg
                    for (src, demux), prefixes in zip(
                        self.__resolved_extra_inputs,
                        self.__ffmpeg_prefixes_list[1:],
                        strict=True,
                    )
                    for arg in ["-t", "0.0001"]
                    + prefixes
                    + (["-f", demux] if demux else [])
                    + ["-i", src]
                ]
                + dict2Args(self.__sourcer_params)
                # input `-t` above rounds to zero (no limit) on coarse timebases (e.g. `lavfi`
                # patterns, looped images), so stop endless sources at the first frame too
                + ["-frames:v", "1", "-f", "null", "-"]
            )
        else:
            meta_cmd = (
                [self.__ffmpeg]
                + (["-hide_banner"] if not self.__verbose_logs else [])
                + self.__ffmpeg_prefixes
                + (["-f", source_demuxer] if source_demuxer else [])
                + ["-i", source]
            )
        # extract metadata, decode, and filter
        metadata = (
            check_sp_output(
                meta_cmd,
                force_retrieve_stderr=True,
                timeout=MAX_TIMEOUT_SUBPROCESS,
            )
            .decode("utf-8")
            .strip()
        )
        # FFmpeg's own error (e.g. `Unrecognized option 'vsync'.`) ends its full output,
        # minus URL credentials (`user:pass@`) so exceptions never leak them into logs
        self.__ff_error = [
            x.strip() for x in strip_url_credentials(metadata).splitlines() if x.strip()
        ][-2:]
        # separate input and output metadata (if available)
        if "Output #" in metadata:
            metadata, self.__metadata_output = metadata.split("Output #")
        # primary `source_*` metadata must only describe input 0
        return re.split(r"^Input #1\b", metadata, maxsplit=1, flags=re.M)[0]

    def __parse_banner(self, banner: str) -> str:
        """
        This Internal method parses container tags, chapters, programs, and per-stream properties from metadata.

        Parameters:
            banner (str): FFmpeg banner of the input source.

        **Returns:** Banner without repeated `Stream #` blocks _(FFmpeg prints a stream once per program it belongs to, but `0:v:N` counts unique streams)_.
        """
        self.__source_tags, self.__source_chapters = {}, []
        self.__source_programs, self.__source_streams = [], []
        owner, tags, key = self.__source_tags, None, ""
        program, seen, skip, tags_indent, lines = None, set(), None, 0, []
        for line in banner.split("\n"):
            indent, text = len(line) - len(line.lstrip()), line.strip()
            if skip is not None and indent > skip:
                continue
            skip = None
            lines.append(line)
            # `key : value` lines of a `Metadata:` block (continuation lines have no key)
            if tags is not None and indent > tags_indent and ":" in text:
                name, _, value = text.partition(":")
                if name.strip():
                    key = name.strip()
                    tags[key] = value.strip()
                else:
                    tags[key] += "\n" + value.strip()
                continue
            tags = None
            if text == "Metadata:":
                tags, tags_indent = owner, indent
            elif text.startswith("Input #"):
                owner = self.__source_tags
            elif chapter := re.match(r"Chapter #\d+:\d+: start (\S+), end (\S+)", text):
                owner = {}
                self.__source_chapters.append(
                    {"start_sec": float(chapter[1]), "end_sec": float(chapter[2]), "tags": owner}
                )
            elif prog := re.match(r"Program (\d+)", text):
                owner = {}
                program = {"id": int(prog[1]), "streams": [], "tags": owner}
                self.__source_programs.append(program)
            elif text == "No Program":
                program = None
            elif stream := re.match(
                r"Stream #\d+:(\d+)(?:\[(\w+)\])?(?:\(([^)]+)\))?(?:,[^:]*)?:\s(\w+):\s([\w-]+)(?:\s\(([^()/]+)\))?",
                text,
            ):
                index = int(stream[1])
                program is not None and program["streams"].append(index)
                if index in seen:
                    skip = indent
                    lines.pop()
                    continue
                seen.add(index)
                owner = {}
                start = re.search(r",\sstart\s(-?\d+(?:\.\d+)?)", text)
                tbn = re.search(r"(\d+(?:\.\d+)?)(k?)\stbn", text)
                # trailing `(default) (hearing impaired)`, named as `-dispositions` flags
                trailing = re.search(r"(?:\s\([a-z -]+\))*$", text)[0]
                self.__source_streams.append(
                    {
                        "index": index,
                        "id": stream[2] or "",
                        "type": stream[4].lower(),
                        "codec": stream[5],
                        "profile": stream[6] or "",
                        "language": stream[3] or "",
                        "start_sec": float(start[1]) if start else None,
                        "tbn": float(tbn[1]) * (1000 if tbn[2] else 1) if tbn else None,
                        # skip decoder names, e.g. `(srt)` in `Subtitle: subrip (srt) (default)`
                        "disposition": [
                            d
                            for x in re.findall(r"\(([^)]+)\)", trailing)
                            if (d := re.sub(r"[ -]", "_", x)) in DISPOSITIONS
                        ],
                        "tags": owner,
                    }
                )
        return "\n".join(lines)

    def __extract_video_bitrate(self, default_stream: int = 0) -> str:
        """
        This Internal method parses default video-stream bitrate from metadata.

        Parameters:
            default_stream (int): selects specific video-stream in case of multiple ones.

        **Returns:** Default Video bitrate as string value.
        """
        identifiers = ["Video:", "Stream #"]
        video_bitrate_text = [
            line.strip()
            for line in self.__ffsp_output.split("\n")
            if all(x in line for x in identifiers)
        ]
        if video_bitrate_text:
            selected_stream = video_bitrate_text[
                (
                    default_stream
                    if default_stream > 0 and default_stream < len(video_bitrate_text)
                    else 0
                )
            ]
            filtered_bitrate = re.findall(r",\s[0-9]+\s\w\w[\/]s", selected_stream.strip())
            if len(filtered_bitrate):
                default_video_bitrate = filtered_bitrate[0].split(" ")[1:3]
                final_bitrate = "{}{}".format(
                    int(default_video_bitrate[0].strip()),
                    "k" if (default_video_bitrate[1].strip().startswith("k")) else "M",
                )
                return final_bitrate
        return ""

    def __extract_video_decoder(self, default_stream: int = 0) -> str:
        """
        This Internal method parses default video-stream decoder from metadata.

        Parameters:
            default_stream (int): selects specific video-stream in case of multiple ones.

        **Returns:** Default Video decoder as string value.
        """
        assert isinstance(default_stream, int), "Invalid input!"
        identifiers = ["Video:", "Stream #"]
        meta_text = [
            line.strip()
            for line in self.__ffsp_output.split("\n")
            if all(x in line for x in identifiers)
        ]
        if meta_text:
            selected_stream = meta_text[
                (default_stream if default_stream > 0 and default_stream < len(meta_text) else 0)
            ]
            filtered_pixfmt = re.findall(r"Video:\s[a-z0-9_-]*", selected_stream.strip())
            if filtered_pixfmt:
                return filtered_pixfmt[0].split(" ")[-1]
        return ""

    def __extract_video_pixfmt(self, default_stream: int = 0, extract_output: bool = False) -> str:
        """
        This Internal method parses default video-stream pixel-format from metadata.

        Parameters:
            default_stream (int): selects specific video-stream in case of multiple ones.

        **Returns:** Default Video pixel-format as string value.
        """
        identifiers = ["Video:", "Stream #"]
        meta_text = (
            [
                line.strip()
                for line in self.__ffsp_output.split("\n")
                if all(x in line for x in identifiers)
            ]
            if not extract_output
            else [
                line.strip()
                for line in self.__metadata_output.split("\n")
                if all(x in line for x in identifiers)
            ]
        )
        if meta_text:
            selected_stream = meta_text[
                (default_stream if default_stream > 0 and default_stream < len(meta_text) else 0)
            ]
            filtered_pixfmt = re.findall(r",\s[a-z][a-z0-9_-]*", selected_stream.strip())
            if filtered_pixfmt:
                return filtered_pixfmt[0].split(" ")[-1]
        return ""

    def __extract_video_sar_nd_color(self, default_stream: int = 0) -> dict[str, Any]:
        """
        This Internal method parses default video-stream sample aspect ratio and color properties from metadata.

        Parameters:
            default_stream (int): selects specific video-stream in case of multiple ones.

        **Returns:** Default Video SAR(defaults `[1, 1]`), color range/space/primaries/transfer and field order(`""` if unknown) as dictionary value.
        """
        identifiers = ["Video:", "Stream #"]
        meta_text = [
            line.strip()
            for line in self.__ffsp_output.split("\n")
            if all(x in line for x in identifiers)
        ]
        if not meta_text:
            return {}
        selected_stream = meta_text[default_stream if 0 < default_stream < len(meta_text) else 0]
        # codec SAR is `[SAR 1:1 DAR 4:3]`; a differing container SAR follows it
        # unbracketed (`, SAR 4:3 DAR 16:9`) and is the one FFmpeg uses, so take the last
        sar = re.findall(r"SAR\s(\d+):(\d+)", selected_stream)
        result: dict[str, Any] = {
            "sar": [int(x) for x in sar[-1]] if sar else [1, 1],
            "range": "",
            "space": "",
            "primaries": "",
            "transfer": "",
            "field_order": "",
        }
        # pixfmt details, e.g. `yuv420p10le(tv, bt2020nc/bt2020/smpte2084, progressive)`,
        # `yuvj420p(pc, top coded first (swapped))` or `yuv420p(tv, bt709, progressive)`
        details = re.search(
            r"Video:.*?,\s[a-z][a-z0-9_]*\(((?:[^()]|\([^()]*\))*)\)", selected_stream
        )
        for token in details[1].split(", ") if details else []:
            if token in ("tv", "pc"):
                result["range"] = token
            elif token == "progressive" or "first" in token:
                result["field_order"] = token
            else:
                # `space/primaries/transfer`, or a single name when all three match
                parts = ["" if x == "unknown" else x for x in token.split("/")]
                result["space"], result["primaries"], result["transfer"] = (parts * 3)[:3]
        return result

    def __extract_audio_bitrate_nd_samplerate(self, default_stream: int = 0) -> dict[str, str]:
        """
        This Internal method parses default audio-stream bitrate and sample-rate from metadata.

        Parameters:
            default_stream (int): selects specific audio-stream in case of multiple ones.

        **Returns:** Default Audio-stream bitrate, sample-rate, channel layout and sample format as string value.
        """
        identifiers = ["Audio:", "Stream #"]
        meta_text = [
            line.strip()
            for line in self.__ffsp_output.split("\n")
            if all(x in line for x in identifiers)
        ]
        result = {}
        if meta_text:
            selected_stream = meta_text[
                (default_stream if default_stream > 0 and default_stream < len(meta_text) else 0)
            ]
            # filter data
            filtered_audio_bitrate = re.findall(r",\s[0-9]+\s\w\w[\/]s", selected_stream.strip())
            filtered_audio_samplerate = re.findall(r",\s[0-9]+\sHz", selected_stream.strip())
            # `48000 Hz, 5.1(side), fltp` or `48000 Hz, 2 channels, s32 (24 bit)`
            layout_fmt = re.search(r"\d+\sHz,\s([^,]+)(?:,\s(\w+))?", selected_stream)
            result["channel_layout"] = layout_fmt[1] if layout_fmt else ""
            result["sample_fmt"] = (layout_fmt[2] or "") if layout_fmt else ""
            # get audio bitrate metadata
            if filtered_audio_bitrate:
                filtered = filtered_audio_bitrate[0].split(" ")[1:3]
                result["bitrate"] = "{}{}".format(
                    int(filtered[0].strip()),
                    "k" if (filtered[1].strip().startswith("k")) else "M",
                )
            else:
                result["bitrate"] = ""
            # get audio samplerate metadata
            result["samplerate"] = (
                filtered_audio_samplerate[0].split(", ")[1] if filtered_audio_samplerate else ""
            )
        return result

    def __extract_resolution_framerate(
        self, default_stream: int = 0, extract_output: bool = False
    ) -> dict[str, Any]:
        """
        This Internal method parses default video-stream resolution, orientation, and framerate from metadata.

        Parameters:
            default_stream (int): selects specific audio-stream in case of multiple ones.
            extract_output (bool): Whether to extract from output(if true) or input(if false) stream?

        **Returns:** Default Video resolution and framerate as dictionary value.
        """
        # use output metadata if available
        metadata = self.__metadata_output if extract_output else self.__ffsp_output
        # collect video stream lines, pairing each with the rotation found in its
        # own side-data block (label is `displaymatrix:` before FFmpeg 8.1,
        # `Display Matrix:` since), so indexes never drift between the two lists.
        meta_text, orientations = [], []
        in_video = False
        for line in metadata.split("\n"):
            if "Stream #" in line:
                in_video = "Video:" in line
                if in_video:
                    meta_text.append(line.strip())
                    orientations.append(0.0)
            elif in_video and (
                rotation := re.search(r"rotation of (-?\d+(?:\.\d+)?) degrees", line, re.I)
            ):
                orientations[-1] = float(rotation.group(1))
        # use metadata if available
        result = {}
        if meta_text:
            index = default_stream if 0 < default_stream < len(meta_text) else 0
            selected_stream = meta_text[index]

            # filter data
            filtered_resolution = re.findall(r"([1-9]\d+)x([1-9]\d+)", selected_stream.strip())
            filtered_framerate = re.findall(r"\d+(?:\.\d+)?\sfps", selected_stream.strip())
            filtered_tbr = re.findall(r"\d+(?:\.\d+)?\stbr", selected_stream.strip())

            # extract framerate metadata
            if filtered_framerate:
                # calculate actual framerate
                result["framerate"] = float(re.findall(r"[\d\.\d]+", filtered_framerate[0])[0])
            elif filtered_tbr:
                # guess from TBR(if fps unavailable)
                result["framerate"] = float(re.findall(r"[\d\.\d]+", filtered_tbr[0])[0])
            else:
                # unknown (e.g. mixed-rate filtergraph output); keep resolution usable
                result["framerate"] = 0.0

            # extract resolution metadata
            if filtered_resolution:
                result["resolution"] = [int(x) for x in filtered_resolution[0]]

            # extract video orientation metadata
            result["orientation"] = orientations[index]

        return result if result and (len(result) == 3) else {}

    def __extract_duration(self, inseconds: bool = True) -> float | list[str]:
        """
        This Internal method parses stream duration from metadata.

        Parameters:
            inseconds (bool): whether to parse time in second(s) or `HH::mm::ss`?

        **Returns:** Default Stream duration as string value.
        """
        identifiers = ["Duration:"]
        stripped_data = [
            line.strip()
            for line in self.__ffsp_output.split("\n")
            if all(x in line for x in identifiers)
        ]
        if stripped_data:
            t_duration = re.findall(
                r"\d+:[0-5]\d:[0-5]\d(?:\.\d+)?",
                stripped_data[0],
            )
            if t_duration:
                return (
                    sum(float(x) * 60**i for i, x in enumerate(reversed(t_duration[0].split(":"))))
                    if inseconds
                    else t_duration
                )
        return 0
