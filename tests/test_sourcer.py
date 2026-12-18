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

# import the necessary packages
from __future__ import annotations

import logging
import os
import subprocess
from typing import Any

import pytest

from deffcode import Sourcer
from deffcode import ffhelper as ffhelper_module
from deffcode import sourcer as sourcer_module
from deffcode.utils import logger_handler

from .essentials import (
    actual_frame_count_n_frame_size,
    return_generated_frames_path,
    return_static_ffmpeg,
    return_testvideo_path,
)

# define test logger
logger = logging.getLogger("Test_Sourcer")
logger.propagate = False
logger.addHandler(logger_handler())
logger.setLevel(logging.DEBUG)


@pytest.mark.parametrize(
    "source, sourcer_params, custom_ffmpeg",
    [
        (
            return_generated_frames_path(return_static_ffmpeg()),
            {
                "-ffprefixes": "invalid",  # invalid ffprefixes
                "-filter_complex": "loop=loop=3:size=15:start=25",
            },
            return_static_ffmpeg(),
        ),
        (
            "rtmp://live.twitch.tv/",
            {
                "-ffmpeg_download_path": ["invalid"],  # invalid FFmpeg download path
                "-ffprefixes": ["-stream_loop", "3"],
            },
            return_static_ffmpeg(),
        ),
        (
            "unknown://invalid.com/",  # invalid source-1
            {"-force_validate_source": True},  # force_validate_source
            return_static_ffmpeg(),
        ),
        (
            return_testvideo_path(fmt="ao"),
            {"-force_validate_source": ["invalid"]},  # invalid force_validate_source
            return_static_ffmpeg(),
        ),
        (
            return_testvideo_path(),
            {},
            "invalid_ffmpeg",  # invalid FFmpeg
        ),
        (
            [return_testvideo_path(), return_testvideo_path()],
            {
                "-ffprefixes": [["-re"], ["-stream_loop", "-1"]],
            },
            return_static_ffmpeg(),
        ),
        (
            [return_testvideo_path(), return_testvideo_path()],
            {
                "-ffprefixes": "invalid"  # list of lists mismatch
            },
            return_static_ffmpeg(),
        ),
    ],
)
def test_source(
    source: str | list[str], sourcer_params: dict[str, Any], custom_ffmpeg: str
) -> None:
    """
    Paths Source - Test various source paths/urls supported by Sourcer.
    """
    try:
        sourcer = Sourcer(
            source, custom_ffmpeg=custom_ffmpeg, verbose=True, **sourcer_params
        ).probe_stream()
        logger.debug("Found Metadata: `{}`".format(sourcer.retrieve_metadata()))
    except Exception as e:
        if isinstance(e, ValueError) or custom_ffmpeg == "invalid_ffmpeg":
            pytest.xfail("Test Passed!")
        else:
            pytest.fail(str(e))


def test_invalid_source_error() -> None:
    """
    Invalid source error carries FFmpeg's own error, without URL credentials
    """
    with pytest.raises(ValueError, match="FFmpeg says") as e:
        Sourcer(
            "rtsp://bob:s3cret@127.0.0.1:0/x", custom_ffmpeg=return_static_ffmpeg()
        ).probe_stream()
    assert "s3cret" not in str(e.value) and "rtsp://127.0.0.1:0/x" in str(e.value)


def test_missing_ffmpeg_error() -> None:
    """
    Missing FFmpeg raises RuntimeError pointing to install docs (no auto-download on Windows)
    """
    with pytest.raises(RuntimeError, match="installation/ffmpeg_install"):
        Sourcer(return_testvideo_path(), custom_ffmpeg="invalid_ffmpeg")


def test_ffmpeg_download_path_deprecated(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Deprecated `-ffmpeg_download_path` is ignored with a warning, and never reaches FFmpeg
    """
    warnings: list[str] = []
    monkeypatch.setattr(sourcer_module.logger, "warning", lambda msg, *a, **k: warnings.append(msg))
    sourcer = Sourcer(
        return_testvideo_path(),
        custom_ffmpeg=return_static_ffmpeg(),
        **{"-ffmpeg_download_path": "C:/foo"},
    ).probe_stream()
    assert sourcer.retrieve_metadata()["source_has_video"]
    assert any("-ffmpeg_download_path" in w for w in warnings)


@pytest.mark.parametrize(
    "source, default_stream_indexes, params",
    [
        (return_testvideo_path(), [0, 0], ["source_has_video", "source_has_audio"]),
        ("mandelbrot=size=1280x720:rate=30", [0, 0], ["source_has_video"]),
        (return_testvideo_path(fmt="ao"), [3, 2], ["source_has_audio"]),
        (
            "http://devimages.apple.com/iphone/samples/bipbop/bipbopall.m3u8",
            (1, 0),
            ["source_has_video", "source_has_audio"],
        ),
        ("unknown://invalid.com/", (1, "invalid", 0), []),
        ("invalid", (), []),
        (
            return_generated_frames_path(return_static_ffmpeg()),
            (0, 0),
            ["source_has_image_sequence"],
        ),
        (
            [return_testvideo_path(), "mandelbrot=size=1280x720:rate=30"],
            (0, 0),
            ["source_has_video", "sources"],  # tests sources list
        ),
    ],
)
def test_probe_stream_n_retrieve_metadata(
    source: str | list[str],
    default_stream_indexes: tuple[int, ...] | list[int],
    params: list[str],
) -> None:
    """
    Test `probe_stream` and `retrieve_metadata` function.
    """
    try:
        source_demuxer = None
        if isinstance(source, list):
            source_demuxer = [
                "lavfi" if s == "mandelbrot=size=1280x720:rate=30" else None for s in source
            ]
        elif source == "mandelbrot=size=1280x720:rate=30":
            source_demuxer = "lavfi"

        if source == "invalid":
            sourcer = Sourcer(source, custom_ffmpeg=return_static_ffmpeg(), verbose=True)
        else:
            sourcer = Sourcer(
                source,
                custom_ffmpeg=return_static_ffmpeg(),
                source_demuxer=source_demuxer,
                verbose=True,
            ).probe_stream(default_stream_indexes=default_stream_indexes)
        metadata = sourcer.retrieve_metadata()
        logger.debug("Found Metadata: `{}`".format(metadata))

        # Test sources exists and is valid
        if "sources" in params:
            assert "sources" in metadata and len(metadata["sources"]) == len(source), (
                "Multi-input Test Failed!"
            )

        assert all(
            metadata.get(x, metadata["sources"] if x == "sources" else False) for x in params
        ), "Test Failed!"

        is_skipped = False
        if isinstance(source, list) or (
            source.startswith("http")
            or source.endswith(("png", "aac"))  # no video frames to count
            or source == "mandelbrot=size=1280x720:rate=30"
        ):
            is_skipped = True

        if is_skipped:
            logger.debug("Skipped check!")
        else:
            assert metadata["approx_video_nframes"] >= actual_frame_count_n_frame_size(source)[0], (
                "Test Failed for frames count!"
            )
    except Exception as e:
        if isinstance(e, ValueError) or (
            source in ["invalid", "unknown://invalid.com/"] and isinstance(e, AssertionError)
        ):
            pytest.xfail("Test Still Passed!")
        else:
            pytest.fail(str(e))


def test_multi_input_primary_metadata() -> None:
    """
    Primary `source_*` metadata must describe input 0 only, even with a
    nonzero default video stream index and a combined filtergraph probe.
    """
    metadata = (
        Sourcer(
            [
                "testsrc=size=320x240:rate=25:duration=2",
                "testsrc=size=160x120:rate=10:duration=2",
            ],
            source_demuxer="lavfi",
            **{"-filter_complex": "[0:v][1:v]overlay"},
        )
        .probe_stream(default_stream_indexes=(1, 0))
        .retrieve_metadata()
    )
    assert metadata["source_video_resolution"] == [320, 240]
    assert metadata["source_video_framerate"] == 25.0
    assert [s["source_video_resolution"] for s in metadata["sources"]] == [
        [320, 240],
        [160, 120],
    ]


def test_multi_stream_indexes(monkeypatch: Any) -> None:
    """
    Stream indexes are per type (`0:v:N`); out-of-range ones warn and fall back to stream 0.
    Stream count is reported, and nothing warns for index 0.
    """
    src = "color=c=red:s=320x240:r=25:d=2[out0];color=c=blue:s=160x120:r=30:d=2[out1]"
    warnings: list[str] = []
    monkeypatch.setattr(sourcer_module.logger, "warning", warnings.append)
    for indexes, resolution, framerate, n_warnings in [
        ((1, 0), [160, 120], 30.0, 0),
        ((5, 0), [320, 240], 25.0, 1),
        ((0, 0), [320, 240], 25.0, 1),
    ]:
        metadata = (
            Sourcer(src, source_demuxer="lavfi")
            .probe_stream(default_stream_indexes=indexes)
            .retrieve_metadata()
        )
        assert metadata["source_video_resolution"] == resolution
        assert metadata["source_video_framerate"] == framerate
        assert len(warnings) == n_warnings
        assert metadata["source_video_streams"] == 2


@pytest.mark.parametrize("label", ["displaymatrix", "Display Matrix"])  # FFmpeg < 8.1, >= 8.1
def test_orientation_parsing(label: str) -> None:
    """
    Rotation must parse with either side-data label and stay paired with its
    own video stream (audio streams and unrotated streams in between).
    """
    banner = f"""Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'multi.mp4':
  Stream #0:0[0x1](und): Video: h264 (Main), yuv420p, 1280x720, 25 fps, 25 tbr, 12800 tbn
  Stream #0:1[0x2](und): Audio: aac (LC), 44100 Hz, stereo, fltp, 128 kb/s
  Stream #0:2[0x3](und): Video: h264 (Main), yuv420p, 640x360, 30 fps, 30 tbr, 15360 tbn
    Side data:
      {label}: rotation of -90.00 degrees"""
    sourcer = Sourcer(return_testvideo_path(), custom_ffmpeg=return_static_ffmpeg())
    sourcer._Sourcer__ffsp_output = banner
    extract = sourcer._Sourcer__extract_resolution_framerate
    assert extract(default_stream=0)["orientation"] == 0.0
    assert extract(default_stream=1) == {
        "framerate": 30.0,
        "resolution": [640, 360],
        "orientation": -90.0,
    }


def test_orientation_and_relative_path(tmp_path: Any, monkeypatch: Any) -> None:
    """
    Real rotated clip reports its rotation, and a relative DASH manifest path
    (which FFmpeg's dash demuxer can't open) probes fine.
    """
    ffmpeg = return_static_ffmpeg()
    monkeypatch.chdir(tmp_path)
    os.makedirs("dash")
    video = return_testvideo_path(fmt="vo")

    def run(*cmd: str) -> int:
        return subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", *cmd]).returncode

    # `-display_rotation` needs FFmpeg 6.0+, older ones only honor the legacy `rotate` tag
    if run("-display_rotation", "90", "-i", video, "-c", "copy", "rot.mp4"):
        run("-i", video, "-c", "copy", "-metadata:s:v:0", "rotate=90", "rot.mp4")
    assert not run("-i", video, "-c", "copy", "-f", "dash", "dash/a.mpd")

    rot = Sourcer("rot.mp4", custom_ffmpeg=ffmpeg).probe_stream().retrieve_metadata()
    assert rot["source_video_orientation"] == 90.0

    dash = Sourcer("dash/a.mpd", custom_ffmpeg=ffmpeg).probe_stream().retrieve_metadata()
    assert dash["source_video_resolution"] == [1280, 720]


@pytest.mark.parametrize(
    "video, sar, dar, color",
    [
        (  # HDR10, anamorphic (FFmpeg >= 5.x adds per-stream `start`)
            "hevc (Main 10), yuv420p10le(tv, bt2020nc/bt2020/smpte2084, progressive), 1440x1080 [SAR 4:3 DAR 16:9], 25 fps, 25 tbr, 1k tbn, start 10.000000",
            [4, 3],
            [16, 9],
            ["tv", "bt2020nc", "bt2020", "smpte2084"],
        ),
        (  # single name when space = primaries = transfer
            "h264 (High), yuv420p(tv, bt709, progressive), 1920x1080 [SAR 1:1 DAR 16:9], 25 fps, 25 tbr, 1k tbn",
            [1, 1],
            [16, 9],
            ["tv", "bt709", "bt709", "bt709"],
        ),
        (  # unknowns, nested field order parens, container SAR overriding codec SAR
            "h264 (High), yuvj420p(pc, bt709/unknown/unknown, top coded first (swapped)), 720x576 [SAR 1:1 DAR 5:4], SAR 16:15 DAR 4:3, 25 fps, 25 tbr, 1k tbn",
            [16, 15],
            [4, 3],
            ["pc", "bt709", "", ""],
        ),
        (  # no details or SAR at all (FFmpeg 4.4 rawvideo)
            "rawvideo (I420 / 0x30323449), yuv444p, 720x576, 25 fps, 25 tbr, 25 tbn, 25 tbc",
            [1, 1],
            [5, 4],
            ["", "", "", ""],
        ),
    ],
)
def test_banner_metadata_parsing(
    monkeypatch: Any, video: str, sar: list[int], dar: list[int], color: list[str]
) -> None:
    """
    SAR/DAR, color, start time, non-`fltp` audio bitrate, and durations >= 24h parse from banner.
    """
    banner = f"""Input #0, matroska,webm, from 'x.mkv':
  Duration: 25:00:01.50, start: 10.000000, bitrate: 251 kb/s
  Stream #0:0: Video: {video} (default)
  Stream #0:1: Audio: pcm_s16le, 44100 Hz, stereo, s16, 1411 kb/s"""
    monkeypatch.setattr(Sourcer, "_Sourcer__validate_source", lambda *args, **kwargs: banner)
    metadata = Sourcer("x.mkv").probe_stream().retrieve_metadata()
    assert metadata["source_video_sar"] == sar
    assert metadata["source_video_dar"] == dar
    assert [
        metadata["source_video_color_" + k] for k in ("range", "space", "primaries", "transfer")
    ] == color
    assert metadata["source_start_sec"] == 10.0
    assert metadata["source_duration_sec"] == 90001.5
    assert metadata["source_audio_bitrate"] == "1411k"


def test_banner_streams_parsing(monkeypatch: Any) -> None:
    """
    Container tags (multi-line), chapters, programs (stream printed twice), per-stream
    id/language/start/tbn/disposition/tags, profile, field order, audio layout/format,
    stream counts, and container bitrate parse from banner.
    """
    banner = """Input #0, mpegts, from 'x.ts':
  Metadata:
    title           : My Movie
    comment         : line one
                    : line two
  Duration: 00:00:02.00, start: 1.440000, bitrate: 1121 kb/s
  Chapters:
    Chapter #0:0: start 0.000000, end 1.000000
      Metadata:
        title           : Intro
  Program 1
    Metadata:
      service_name    : P1
  Stream #0:0[0x100]: Video: h264 (High 4:4:4 Predictive) ([27][0][0][0] / 0x001B), yuv420p(tv, bt709, top first), 720x576 [SAR 16:15 DAR 4:3], 25 fps, 25 tbr, 90k tbn, start 1.440000 (default)
    Side data:
      CPB properties: bitrate max/min/avg: 0/0/0 buffer size: 49152 vbv_delay: N/A
  Program 2
  Stream #0:0[0x100]: Video: h264 (High 4:4:4 Predictive) ([27][0][0][0] / 0x001B), yuv420p(tv, bt709, top first), 720x576 [SAR 16:15 DAR 4:3], 25 fps, 25 tbr, 90k tbn, start 1.440000 (default)
  Stream #0:1[0x101](fre): Audio: aac (LC) ([15][0][0][0] / 0x000F), 48000 Hz, 5.1(side), fltp, 384 kb/s (dub) (hearing impaired)
    Metadata:
      title           : French dub
  No Program
  Stream #0:2(eng): Audio: pcm_s24le, 48000 Hz, 2 channels, s32 (24 bit), 2304 kb/s
  Stream #0:3: Video: mjpeg (Baseline), yuvj420p(pc, bt470bg/unknown/unknown), 300x300 [SAR 1:1 DAR 1:1], 90k tbr, 12800 tbn (attached pic)
  Stream #0:4[0x2](und), 1, 1/1000: Subtitle: subrip (srt) (default)"""
    monkeypatch.setattr(Sourcer, "_Sourcer__validate_source", lambda *args, **kwargs: banner)
    metadata = Sourcer("x.ts").probe_stream(default_stream_indexes=(0, 1)).retrieve_metadata()
    assert metadata["source_tags"] == {"title": "My Movie", "comment": "line one\nline two"}
    assert metadata["source_chapters"] == [
        {"start_sec": 0.0, "end_sec": 1.0, "tags": {"title": "Intro"}}
    ]
    assert metadata["source_programs"] == [
        {"id": 1, "streams": [0], "tags": {"service_name": "P1"}},
        {"id": 2, "streams": [0, 1], "tags": {}},
    ]
    assert metadata["source_streams"][:2] == [
        {
            "index": 0,
            "id": "0x100",
            "type": "video",
            "codec": "h264",
            "profile": "High 4:4:4 Predictive",
            "language": "",
            "start_sec": 1.44,
            "tbn": 90000.0,
            "disposition": ["default"],
            "tags": {},
        },
        {
            "index": 1,
            "id": "0x101",
            "type": "audio",
            "codec": "aac",
            "profile": "LC",
            "language": "fre",
            "start_sec": None,
            "tbn": None,
            "disposition": ["dub", "hearing_impaired"],
            "tags": {"title": "French dub"},
        },
    ]
    assert [s["profile"] for s in metadata["source_streams"][2:4]] == ["", "Baseline"]
    # debug-level header fields (`, 1, 1/1000`), decoder name `(srt)` isn't a disposition
    sub = metadata["source_streams"][4]
    assert (sub["id"], sub["type"], sub["codec"], sub["language"]) == (
        "0x2",
        "subtitle",
        "subrip",
        "und",
    )
    assert sub["disposition"] == ["default"]
    assert metadata["source_streams"][3]["tbn"] == 12800.0
    assert metadata["source_video_profile"] == "High 4:4:4 Predictive"
    assert metadata["source_video_field_order"] == "top first"
    assert metadata["source_video_color_space"] == "bt709"
    assert metadata["source_bitrate"] == "1121k"
    assert metadata["source_audio_channel_layout"] == "2 channels"
    assert metadata["source_audio_sample_fmt"] == "s32"
    assert metadata["source_audio_bitrate"] == "2304k"
    assert (metadata["source_video_streams"], metadata["source_audio_streams"]) == (2, 2)
    assert metadata["source_video_attached_pics"] == [1]


@pytest.mark.parametrize(
    "source, sourcer_params",
    [
        ("testsrc2=s=320x240:r=30", {"-vf": "fps=20"}),
        (
            ["testsrc2=s=320x240:r=30", "testsrc2=s=320x240:r=30"],
            {"-filter_complex": "hstack=inputs=2,fps=20"},
        ),
        # endless audio along with video
        ("testsrc2=s=320x240:r=30[out0];sine[out1]", {"-vf": "fps=20"}),
    ],
)
def test_endless_source_probe(
    monkeypatch: pytest.MonkeyPatch, source: Any, sourcer_params: dict[str, Any]
) -> None:
    """
    Testing metadata probe of endless sources ends by itself with output options,
    instead of hitting subprocess timeout (#105)
    """
    warnings: list[str] = []
    monkeypatch.setattr(ffhelper_module.logger, "warning", warnings.append)
    demuxer = ["lavfi"] * len(source) if isinstance(source, list) else "lavfi"
    sourcer = Sourcer(
        source, source_demuxer=demuxer, custom_ffmpeg=return_static_ffmpeg(), **sourcer_params
    ).probe_stream()
    metadata = sourcer.retrieve_metadata()
    assert not [w for w in warnings if "exceeded timeout" in w]
    assert metadata["output_framerate"] == 20.0
