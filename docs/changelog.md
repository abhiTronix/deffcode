<!--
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
-->

# Release Notes

## v0.3.3 (2026-12-19) :material-new-box:

???+ new "New Features"
    - [x] **FFdecoder:**
        * Added `-stabilize` exclusive parameter for two-pass video stabilization via FFmpeg's vid.stab filters _(optional, original frames are decoded with a warning if unsupported)_ _(#116)_.
            * 💬 Use `True` for default options, or a dictionary of options of either filter _(e.g. `{"shakiness": 8, "smoothing": 30}`)_.

???+ success "Updates/Improvements"
    - [x] **Tests:**
        * Added coverage for `-stabilize` with steady, black, noisy, tiny, damaged and other edge case sources, and for its fallbacks.
        * Added coverage for `-disable_ffmpeg_window` with FFmpeg launched through a shim.
        * Added coverage for `check_sp_output()` console windows on Windows.
    - [x] **CI:**
        * `prepare_dataset.sh` now downloads stabilization test clips too.
    - [x] **Docs:**
        * Added Stabilizing Video recipes, with instructions to compile FFmpeg with vid.stab.
        * Documented `-stabilize` exclusive parameter.
        * Updated docs announcement banner for v0.3.3 release.

??? bug "Bug-fixes"
    - [x] **FFhelper:**
        * Fixed FFmpeg startup checks opening console windows on Windows in apps without a console _(e.g. `pythonw`, or windowed `.exe` files)_, with any FFmpeg _(#113)_.
    - [x] **FFdecoder:**
        * Fixed `-disable_ffmpeg_window` yielding no frames, and opening an FFmpeg window, on Windows when FFmpeg is a launcher shim _(e.g. Chocolatey)_. FFmpeg now starts with `CREATE_NO_WINDOW` instead of `DETACHED_PROCESS` _(#113)_.
    - [x] **Docs:**
        * Fixed VidGear install links in recipes pointing to OpenCV's PyPI page.

??? question "Pull Requests"
    * PR #117
    * PR #115
    * PR #114

&nbsp;

&nbsp;

## v0.3.2 (2026-12-18)

??? success "Updates/Improvements"
    - [x] **FFhelper:**
        * Added `kill_process()` helper, stopping the whole FFmpeg process tree on Windows via Windows API _(no slow `taskkill` subprocess)_.
        * Failed device discovery on Linux now gives its likely reason in the `RuntimeError` itself, instead of logging it.
    - [x] **FFdecoder:**
        * `terminate()` can now be called from multiple threads: later callers wait for the first one, then return the same exit code.
        * `terminate()` now stops FFmpeg before closing its pipes, except when FFmpeg has to finalize `-extra_outputs` or is exiting after stream end.
        * `-extract_metadata` now yields exactly the source's own frames _(`-fps_mode passthrough`)_, and warns if `-r`, `-fpsmax`, `-fps_mode` or `-vsync` is defined.
    - [x] **Tests:**
        * Added coverage for FFmpeg launched through a shim, and for concurrent `terminate()` on a stalled source.
        * Added coverage for `-extract_metadata` on a Variable-Frame-Rate source, and with output option `-ss`.
        * Added coverage for metadata probe of endless sources with output options.
        * Added coverage for failed device discovery on Linux.
        * Added coverage for silent import.
    - [x] **Docs:**
        * Documented `-extra_outputs` left unplayable by `terminate()` on a stalled live source _(Windows)_, and its remedies.
        * Updated docs announcement banner for v0.3.2 release.

??? bug "Bug-fixes"
    - [x] **FFhelper:**
        * Fixed real FFmpeg left running on Windows when FFmpeg is a launcher shim _(e.g. Chocolatey)_, in both `FFdecoder.terminate()` and `check_sp_output()` _(#101)_.
        * Fixed `check_sp_output()` blocking past its `timeout` while an orphaned FFmpeg held its pipes _(#101)_.
        * Fixed device discovery on Linux crashing with `FileNotFoundError` when `v4l2-ctl` is not installed, instead of suggesting `v4l-utils` package _(#106)_.
        * Fixed device discovery on Linux blaming `video` group permissions when no camera exists _(#103)_.
    - [x] **FFdecoder:**
        * Fixed `terminate()` raising `AttributeError` when called from two threads at once _(#107)_.
        * Fixed `terminate()` hanging while another thread was reading frames from a stalled source.
        * Fixed `-extra_outputs` files left unfinalized _(e.g. `moov atom not found`)_ on early `terminate()` with `-extract_metadata`.
        * Fixed `terminate()` logging at INFO level with `verbose=False` _(#102)_.
        * Fixed `-extract_metadata` pairing frames with wrong metadata, then stalling 10 seconds per frame, when FFmpeg duplicates frames _(e.g. Variable-Frame-Rate sources, or `-skip_frame nokey`)_ _(#104)_.
        * Fixed `-extract_metadata` pairing frames with metadata of wrong frames when seeking with output option `-ss` _(#110)_.
    - [x] **Utilities:**
        * Fixed DeFFcode version being logged on every import. It's now logged only with `verbose=True` _(#102)_.
    - [x] **Sourcer:**
        * Fixed metadata probe taking 10 seconds on endless sources _(e.g. `lavfi` patterns, or looped images)_ when an output option like `-vf` is defined _(#105)_.

??? question "Pull Requests"
    * PR #112
    * PR #111
    * PR #109
    * PR #108

&nbsp;

&nbsp;

## v0.3.1 (2026-12-12)

??? new "New Features"
    - [x] **Sourcer:**
        * Added `source_video_profile` metadata key, reporting the codec profile _(e.g. `Main 10`, `High 4:4:4 Predictive`)_.
        * Added `source_video_field_order` metadata key, reporting interlacing _(`progressive`, `top first`, `bottom first`, `top coded first (swapped)`, `bottom coded first (swapped)`, or `""` when untagged)_.
        * Added `source_bitrate` metadata key, reporting container bitrate _(Matroska, MPEG-TS, HLS and raw streams often have no per-stream bitrate)_.
        * Added `source_audio_channel_layout`, `source_audio_sample_fmt` and `source_audio_streams` metadata keys.
        * Added `source_streams` metadata key, listing every stream's index, id, type, codec, profile, language, start time, time base, disposition and tags.
            * 💬 Disposition flags are named as in FFmpeg's `-dispositions` list _(e.g. `attached_pic`, `hearing_impaired`)_.
        * Added `source_tags`, `source_chapters` and `source_programs` metadata keys, reporting container tags _(e.g. `creation_time`)_, chapters and programs.
    - [x] **FFdecoder:**
        * Added warning for interlaced sources _(combed frames)_, suggesting `-vf bwdif=mode=send_frame`. Not logged when `-vf`/`-filter_complex` is defined.

??? success "Updates/Improvements"
    - [x] **CI:**
        * Replaced AppVeyor with CircleCI Windows pipeline _(Python 3.11-3.14)_, path-filtered against previous `master` pipeline commit or PR base revision, with coverage via `codecov-cli`.
        * Added automated PyPI upload of release assets on release publish, via trusted publishing _(no stored token)_.
        * Docs are now built and link-checked on every push, PR and release; deploy jobs merged into one and push `gh-pages` with `GITHUB_TOKEN` instead of a personal access token.
        * Ruff pinned to `0.17.6` _(also in contribution guide)_, and runs lint/format checks as own step before tests.
        * Removed unused `six`, `codecov` and `cython` pip installs from CI.
        * CircleCI Windows pipeline now installs FFmpeg on system `PATH` via Chocolatey, since FFmpeg is no longer auto-downloaded on Windows _(#98)_.
        * Azure macOS pipeline now installs brew dependencies from [Intelbrew](https://intelbrew.sh) bottles, with cached `homebrew/core` tap, since Homebrew no longer bottles for Intel macOS _(source builds timed out)_.
        * Docs are now built with `--strict`, so zensical warnings _(missing images, unresolved references)_ fail the check.
        * Bumped `codecov/codecov-action` to `v7`.
    - [x] **Maintenance:**
        * `check_links.sh` now validates `#fragment` anchors across pages.
        * Removed dead `ALTBINARIES_DATE` empty check from `prepare_dataset.sh`.
        * Pruned stale ruff per-file-ignores; package re-exports declared in `__all__`.
        * Moved docs assets from `docs/overrides/assets` to `docs/assets` _(served paths unchanged)_.
        * Bumped version to `0.3.1`.
    - [x] **Packaging:**
        * Added PEP 561 `py.typed` marker.
        * Switched to SPDX `license = "Apache-2.0"` _(requires `setuptools>=77`)_.
        * Removed unused `cython` runtime dependency.
    - [x] **Sourcer:**
        * Video/audio stream counts and cover art indexes now come from a single banner parse, shared with `source_streams`.
    - [x] **Tests:**
        * Added coverage for streams, tags, chapters, programs, profile, field order, audio layout/format and container bitrate parsing, and FFdecoder interlaced warning.
        * Added coverage for `fps` filter frame count and `frame_format="null"` YUV/NV frames, checking frames byte-for-byte against FFmpeg.
        * Added coverage for `-frames:v` with endless `-extra_outputs`, credential-free invalid source error, and debug-level/decoder-named stream headers.
        * Removed FFmpeg auto-download tests; added coverage for the missing FFmpeg `RuntimeError` message and the ignored `-ffmpeg_download_path` parameter.
        * Added coverage for URL credentials removal from logs, in console and `DEFFCODE_LOGFILE` modes, and from FFdecoder's verbose `Executing FFmpeg command` log over HTTP.
        * Invalid source test now uses port `0`, so FFmpeg fails instantly on Windows instead of hitting subprocess timeout.
    - [x] **Docs:**
        * Replaced AppVeyor and black badges in README with CircleCI and ruff ones.
        * Added recipes for decoding interlaced video files, decoding a specific chapter from a video file, and inspecting streams, chapters and programs.
        * Documented new profile, field order, bitrate, audio, stream, tag, chapter and program metadata keys.
        * Added DeFFcode `v0.3.1`+ and VidGear `v0.4.0`+ requirement warnings to WriteGear recipes consuming `YUV`/`NV12` frames.
        * Windows FFmpeg installation doc now recommends WinGet, Chocolatey and Scoop, instead of auto-installation.
        * Added breaking-change warnings for removed FFmpeg auto-download on Windows to FFmpeg installation, Sourcer and FFdecoder params docs.
        * Documented URL credentials removal from logs under `verbose` params, and added `strip_url_credentials`/`redact_url_credentials` to Utils reference.
        * Noted frames stop at user-defined `-frames:v` count even if an extra output keeps FFmpeg running, in FFdecoder `-extra_outputs` docs.
        * Updated docs announcement banner for v0.3.1 release.

??? danger "Breaking Updates/Changes"
    * **FFhelper:**
        - [x] :skull_crossbones: **FFmpeg is no longer auto-downloaded on Windows** _(#98)_. With no `custom_ffmpeg`, DeFFcode APIs now use `ffmpeg` from the system `PATH`, as on Linux and MacOS, and raise `RuntimeError` if it is missing. Install FFmpeg with WinGet, Chocolatey or Scoop, or pass `custom_ffmpeg`. See [FFmpeg Installation](installation/ffmpeg_install.md#windows-ffmpeg-installation).
        - [x] :warning: Removed `download_ffmpeg_binaries()`, `TimeoutHTTPAdapter` and `DEFAULT_TIMEOUT_REQUESTS`, and the `ffmpeg_download_path` parameter of `get_valid_ffmpeg_path()`.
    * **Sourcer/FFdecoder:**
        - [x] :warning: `-ffmpeg_download_path` is deprecated, and ignored with a logged warning.
        - [x] :warning: Missing FFmpeg `RuntimeError` message now links to the FFmpeg installation doc.
    * **Packaging:**
        - [x] :warning: Removed `requests` and `tqdm` runtime dependencies _(only used by FFmpeg auto-download)_.

??? bug "Bug-fixes"
    - [x] **Utils:**
        * Fixed verbose logs leaking URL credentials _(`user:pass@`)_, e.g. in FFdecoder's `Executing FFmpeg command` log _(#99)_: `logger_handler()` now removes them from every log message, in both console and `DEFFCODE_LOGFILE` modes, via new `strip_url_credentials()` and `redact_url_credentials()` helpers. Credentials are stripped up to the last `@` of the authority _(unencoded `@` in password)_, keeping the host when a path or `?`/`#` query has an `@`, and from `logger.exception()` traceback text too. Sourcer's invalid source error now uses the same helper.
    - [x] **FFdecoder:**
        * Fixed frames cut off at source's `approx_video_nframes` with filters adding frames _(e.g. `fps=60`, `setpts=2*PTS`)_ and NUT files _(last frame dropped)_: frames are now read until FFmpeg ends, or user-defined `-frames:v` count is reached _(even if `-extra_outputs` keeps FFmpeg running)_.
        * Fixed `frame_format="null"` with YUV/NV output _(e.g. `-vf format=nv12`)_ yielding two frames per array and wrong `output_frames_pixfmt`: such frames are now patched whole, as with `-enforce_cv_patch`.
    - [x] **Sourcer:**
        * Invalid source error now includes FFmpeg's own error _(e.g. `Unrecognized option 'vsync'.`)_, with URL credentials _(`user:pass@`)_ removed.
        * Fixed `source_streams` dropping streams with debug-level headers _(`-loglevel debug`)_, and listing decoder names _(e.g. `srt`)_ as `disposition` flags.
    - [x] **CI:**
        * Fixed Linux CI matrix testing system Python `3.12` in every job: `sudo pip`/`sudo pytest` bypassed `setup-python`'s interpreter.
        * Fixed Azure Codecov upload's signature check silently failing: Codecov's PGP key now imported from `codecovsecops` keybase account _(`codecovsecurity` deleted)_.
    - [x] **Docs:**
        * Fixed hardware-acceleration recipes _(#90)_: missing commas, `-vsync` _(removed in FFmpeg master)_ replaced with `-fps_mode passthrough`, `crop` moved after `hwdownload` _(no-op on GPU frames)_ with NVENC-sized `320x180`, and `writer.release()` for OpenCV's VideoWriter.
        * Fixed WriteGear `YUV` frames recipe yielding two frames per array: now uses `-enforce_cv_patch`.
        * Fixed chapter decoding recipe seeking past chapter on sources with non-zero `source_start_sec`.
        * Fixed invalid JSON _(trailing comma)_ in metadata recipe output, and noted `disp:` stream specifier needs FFmpeg `7.1`+.
        * Fixed filtergraph recipes calling `WriteGear(output_filename=...)`, renamed `output` in VidGear `v0.3.0`.
        * Fixed 56 broken cross-page anchors: API reference now renders from canonical `deffcode.ffdecoder.FFdecoder`/`deffcode.sourcer.Sourcer` paths; fixed stale docstring, `frame_format`, exclusive-parameters and recipe fragments.

??? question "Pull Requests"
    * PR #100
    * PR #97
    * PR #96
    * PR #95
    * PR #94
    * PR #93

&nbsp;

&nbsp;

## v0.3.0 (2026-11-10)

??? new "New Features"
    - [x] **Sourcer:**
        * Added `source_video_streams` metadata key, reporting the number of embedded video streams.
        * Added `source_video_attached_pics` metadata key, listing per-type indexes of cover art _(attached picture)_ streams.
        * Added `source_video_sar` and `source_video_dar` metadata keys, reporting sample and display aspect ratios _(e.g. `[4, 3]` and `[16, 9]` for anamorphic `1440x1080`)_.
        * Added `source_video_color_range`, `source_video_color_space`, `source_video_color_primaries` and `source_video_color_transfer` metadata keys _(`""` when untagged or `unknown`)_.
        * Added `source_start_sec` metadata key, reporting source start time _(e.g. MPEG-TS captures)_.
            * 💬 Whether `source_duration_sec` includes it depends on the demuxer _(Matroska does, MPEG-TS doesn't)_, so `approx_video_nframes` is unchanged.
    - [x] **FFdecoder:**
        * Added warnings for sources with non-square pixels _(squeezed frames)_ or HDR transfer _(washed out frames)_, suggesting `-vf` filters. Not logged when `-vf`/`-filter_complex` is defined.

??? success "Updates/Improvements"
    - [x] **FFdecoder:**
        * ⚠️ Multi-stream sources without a selection now decode the first real video stream _(with a warning)_, instead of the stream FFmpeg auto-selects _(e.g. highest HLS rendition)_, so frames match metadata.
            * 💬 Cover art _(attached pictures)_ is skipped, wherever it is placed; no warning when only one real video stream remains.
            * 💬 Single-stream sources stay unmapped, and stream selection adds no extra probing except with `-vf`.
        * `-filter_complex` using a single `[0:v:N]` input now sets the video stream index to `N`. Unindexed `[0:v]` counts as stream `0`.
        * Optional `-map 0:v:N?` now sets the video stream index to `N` too.
        * Stream selected by `-map 0:v:N` or `-filter_complex` now wins over a conflicting `-default_stream_indexes` video index.
        * Filtergraph outputs without fixed framerate _(e.g. mixed-rate composites)_ are now output at the selected stream's framerate, or user-defined `-framerate` _(`-r`)_, instead of FFmpeg duplicating frames at its timebase rate.
    - [x] **Sourcer:**
        * Added warning on out-of-range `default_stream_indexes` _(still falls back to stream `0`)_.
    - [x] **Maintenance:**
        * Hardened `scripts/bash/prepare_dataset.sh`: aborts on first error, fails on unsupported OS _(cygwin/mingw treated as windows)_, downloads via `curl -fL` with retries, and accepts optional `ALTBINARIES_DATE` first argument.
        * Added 7z, zip and `tar.*` archives support for FFmpeg download in `prepare_dataset.sh`; Windows now uses `.7z` static builds.
        * Bumped default FFmpeg alt binaries date to `08-11-2026`.
        * Bumped version to `0.3.0`.
        * FFmpeg static archives now unpack to `ffmpeg/bin` on every OS in `prepare_dataset.sh`; simplified `return_static_ffmpeg()` test helper accordingly.
        * Added user to `video` group and granted read/write access to `/dev/video0` for v4l2loopback setup in `prepare_dataset.sh`.
        * Made test temp and FFmpeg static directories world-readable/writable in `prepare_dataset.sh` _(skipped on Windows)_.
        * Ignored `temp` directory.
    - [x] **Tests:**
        * Added coverage for aspect ratio, color, start time, non-`fltp` audio bitrate and 24h+ duration parsing, and FFdecoder anamorphic/HDR warnings.
        * Added coverage for filters' output pixel-format selection across planar, padded, gray and packed RGB sources, checking frames byte-for-byte against FFmpeg.
        * Added coverage for filters' resized frames matching FFmpeg's own output.
        * Added coverage for `-extract_luma`/`-enforce_cv_patch` across YUV chroma subsamplings, alpha and bit-depths, checking frames byte-for-byte against FFmpeg.
        * Added coverage for multi-stream sources: stream selection via index, `-map` _(also optional and conflicting)_ and `-filter_complex`, mixed codecs, out-of-range indexes, unselected-stream fallback, cover art first/last, mixed-rate composites and probe count.
        * Added coverage for orientation parsing with both side-data labels, rotated second stream pairing, and relative DASH manifest probing.
        * Added coverage for video stream shared by two MPEG-TS programs.
        * Rotated test clip now falls back to legacy `rotate` metadata tag on FFmpeg < 6.0, which lacks `-display_rotation`.
        * Added coverage for ±90° rotated sources decoding, with `-custom_resolution` `null` and `-noautorotate`, checking frames byte-for-byte against FFmpeg.
    - [x] **Docs:**
        * Added recipe for decoding anamorphic and HDR video files.
        * Documented new aspect ratio, color and start time metadata keys.
        * Added multi-stream recipes: decoding a specific video stream from a file, a specific HLS rendition, embedded streams as side-by-side composite, and decoding one embedded stream while recording another.
        * Documented per-type indexing and stream selection of `-default_stream_indexes`, and `source_video_streams`/`source_video_attached_pics` metadata keys.
        * Synced README recipe links with docs recipe indexes, adding missing multi-stream, Multi-Input and Multi-Outputs recipes.
        * Noted explicit `(0, x)` index still warns on multi-stream sources in `-default_stream_indexes` docs.
        * Updated Citation to v0.2.9 release and Zenodo DOI.
        * Documented filters' output pixel-format selection rule, and `-extract_luma`/`-enforce_cv_patch` output shapes, dtypes and supported pixel-formats.
        * Documented `-s` handling with filters, with `-custom_resolution` advice for sources changing resolution mid-stream.
        * Documented optional `-map 0:v:N?`, unindexed `[0:v]` as stream `0`, and `-map`/`-filter_complex` precedence over `-default_stream_indexes` video index.
        * Updated docs announcement banner for v0.3.0 release.
        * Documented swapped output frames size for ±90° rotated sources, and picking a real video stream index from `source_video_attached_pics` when cover art comes first in Sourcer.

??? bug "Bug-fixes"
    - [x] **FFdecoder:**
        * ⚠️ Fixed corrupt frames with filters _(e.g. `-vf hflip`)_ and no `frame_format`: filters' passed-through planar pixel-format _(e.g. `yuv420p`)_ was reshaped as packed `(H, W, 3)` frames, with half the frame count for 4:2:0 sources. Frames now stay `rgb24` unless the filters' output pixel-format is gray or packed RGB _(e.g. `format=gray`, `format=bgr24`)_, or YUV/NV with `-enforce_cv_patch`/`-extract_luma`.
            * 💬 Gray and packed RGB sources _(e.g. `gray`, `bgra`)_ with filters keep their pixel-format, as before. Padded ones _(e.g. `bgr0`)_ now output `rgb24` instead of misaligned frames.
            * 💬 SAR warning's suggested `-vf scale=iw*sar:ih,setsar=1` filter no longer needs a trailing `format=rgb24`.
        * ⚠️ Fixed `output_frames_pixfmt` metadata reporting the source pixel-format instead of the decoded one when no filters are defined.
        * Fixed degraded quality of frames resized by filters _(e.g. `-vf scale`)_: FFdecoder's added `-s` FFmpeg parameter made FFmpeg insert a second scaler after them, so chroma was resampled twice. `-s` is now only added for `-custom_resolution` or without filters, and frames match FFmpeg's own output.
        * ⚠️ Fixed misaligned frames with `-extract_luma`/`-enforce_cv_patch` on YUV pixel-formats other than 8-bit 4:2:0 _(e.g. `yuv422p`, `yuv444p`, `yuv420p10le`, `p010le`)_: frames were read as 8-bit 4:2:0 sized. Frame size and dtype now follow pixel-format's chroma subsampling and bit-depth, and `p0xx` ones are supported too.
        * ⚠️ Fixed `-default_stream_indexes` only changing reported metadata; its video index now also selects the decoded stream via auto `-map 0:v:N` for single sources.
        * Fixed plain `-map 0:v:N` decoding stream `N` with stream `0`'s size, framerate, decoder and frame count; it now sets the video index too.
        * Fixed wrong output size with `-vf` on multi-stream sources; probe now measures the selected stream.
        * Fixed out-of-range video index with `-vf` losing the filtered size; it falls back to stream `0` like Sourcer.
        * Fixed `TypeError` crash when filtergraph output has no fixed framerate _(e.g. mixed-rate composites)_.
        * Fixed frames misread when `output_frames_resolution` metadata is updated with filters defined; `-s` is now added back if it differs from filters' probed output size.
        * ⚠️ Fixed ±90° rotated sources _(e.g. phone portrait videos)_ without filters squeezed back into coded size: `-s` used unrotated `source_video_resolution` after FFmpeg's auto-rotation. Its width and height are now swapped, unless `-noautorotate` is in `-ffprefixes`, and frames match FFmpeg's own output.
    - [x] **Sourcer:**
        * Fixed empty `source_audio_bitrate` for audio sample formats other than `fltp` _(e.g. PCM `s16`, FLAC, ALAC)_.
        * Fixed `source_duration_sec` of `0` for sources of 24 hours or longer.
        * Fixed video resolution discarded when stream has no `fps`/`tbr` _(e.g. mixed-rate filtergraph output)_; framerate now `0.0`.
        * Fixed `ValueError` on sources whose first video stream is cover art, while real video streams exist.
        * Fixed `source_video_orientation` always `0.0` on FFmpeg 8.1+, which renamed `displaymatrix:` side-data label to `Display Matrix:`.
        * Fixed rotation of a second video stream reported for the first one, and `IndexError` with nonzero video `default_stream_indexes`; each rotation now pairs with its own stream.
        * Fixed probing relative `.mpd` _(DASH)_ manifest paths, which FFmpeg's dash demuxer fails on; local paths are now passed absolutized.
        * Fixed output metadata _(`output_frames_resolution`, `output_framerate`, `output_frames_pixfmt`)_ read from output stream at input's video index _(e.g. an `-extra_outputs` recording branch)_, instead of the primary output.
        * Fixed streams shared by several programs _(e.g. multi-program MPEG-TS)_ counted once per program, causing duplicate video streams, a false "none is selected" warning, and `0` frames for an index past the real stream count.
    - [x] **Maintenance:**
        * Fixed malformed `chattr` call in `prepare_dataset.sh`; undeletable test file is now created inside `Test_videos` directory.
        * Fixed audio-only test fixture path pointing at `BigBuckBunny_4sec_AO.mp4` instead of downloaded `.aac`, and its video frame-count check.
    - [x] **Docs:**
        * Fixed stale `added-new-attributes` anchor in advanced recipes index.

??? question "Pull Requests"
    * PR #88
    * PR #87
    * PR #84
    * PR #82

&nbsp;

&nbsp;

## v0.2.9 (2026-11-01)

??? new "New Features"
    - [x] **FFdecoder:**
        * Added **multiple FFmpeg outputs** support via new `-extra_outputs` exclusive parameter, generating additional outputs _(files, network streams, `tee` muxer, etc.)_ from the **same** FFmpeg pipeline alongside decoded frames.
            * 💬 Values are appended verbatim after the rawvideo pipe output (`-f rawvideo -`), so its output options never affect frames delivered to Python.
            * Filtergraph labels consumed only by `-extra_outputs` are auto-mapped into Sourcer probe, avoiding FFmpeg's "unconnected output" error.
        * Added **FFmpeg stderr capture** via new `-capture_stderr` exclusive parameter, recording last 50 stderr lines for diagnosing pipeline failures.
            * Added `stderr_tail` property exposing captured stderr lines.
            * 💬 On non-zero FFmpeg exit mid-stream, captured lines are logged at error level as `generateFrame()` generator ends.
        * Added `returncode` property holding FFmpeg process exit code.
    - [x] **Docs:**
        * Added new **Multi-Outputs Configurations** recipe: recording while decoding, same/different filtering per output, and encode once → duplicate to file and stream.
        * Documented `-extra_outputs` and `-capture_stderr` exclusive parameters.

??? success "Updates/Improvements"
    - [x] **FFdecoder:**
        * `terminate()` now returns FFmpeg exit code _(or `None` if no process was launched)_.
        * `terminate()` now waits for FFmpeg to finalize `-extra_outputs` _(trailers/moov)_ or exit cleanly after stream end, before forcing termination.
        * `terminate()` now escalates `SIGTERM` → `SIGKILL` if FFmpeg stays unresponsive past `TERMINATE_TIMEOUT_SUBPROCESS`.
        * Verbose stderr output is echoed to console when stderr is piped for capture/metadata extraction.
    - [x] **FFhelper:**
        * `check_sp_output` no longer inherits parent's stdin _(defaults to `subprocess.DEVNULL`)_, avoiding blocking on unexpected input reads.
    - [x] **Sourcer:**
        * Dropped `-clones` from multi-input per-source probes.
    - [x] **Packaging:**
        * Bumped version to `0.2.9`.
    - [x] **CI/CD:**
        * Pinned runners to `ubuntu-24.04` instead of `ubuntu-latest`.
        * Installed Zensical and `mike` fork in docs deployer.
        * Added relative docs links check before deploying dev docs.
    - [x] **Maintenance:**
        * Added `scripts/bash/check_links.sh` relative link checker script with whitelist.
        * Ignored `.claude-docs` directory.
    - [x] **Tests:**
        * Added coverage for `-extra_outputs` side outputs, early terminate and invalid values.
        * Added coverage for stderr capture, exit codes _(including after full stream decode)_ and metadata setter fix.
        * Added coverage for `check_sp_output` stdin handling.
    - [x] **Docs:**
        * Migrated docs engine from **MkDocs** to **Zensical**.
        * Adapted relative links to Zensical path resolution.
        * Added Multi-Outputs Configurations to key features in docs index and linked its recipes in README.
        * Updated Citation to v0.2.8 release and Zenodo DOI.

??? bug "Bug-fixes"
    - [x] **FFdecoder:**
        * Fixed `terminate()` skipping cleanup and losing exit code when FFmpeg process had already exited.
        * Fixed exit code reported on clean stream end; now `0` instead of terminate signal code.
        * Fixed `.format()` called on logger return value instead of message inside `metadata` setter warning.
    - [x] **Docs:**
        * Fixed pre-existing broken internal links.

??? question "Pull Requests"
    * PR #79
    * PR #77
    * PR #76

&nbsp;

&nbsp;

## v0.2.8 (2026-10-18)

??? new "New Features"
    - [x] **FFhelper:**
        * Added configurable **subprocess timeout** support to `check_sp_output`, preventing indefinite hangs on frozen FFmpeg streams.
            * Added `MAX_TIMEOUT_SUBPROCESS` (default `10.0`s) and `TERMINATE_TIMEOUT_SUBPROCESS` (default `2.0`s) constants, overridable via environment variables.
            * 💬 On timeout, performs a graceful two-step shutdown: sends `SIGTERM` first, then escalates to `SIGKILL` if the process stays unresponsive.
    - [x] **Core:**
        * Added official support for Python `3.14.x` legacies.
    - [x] **Docs:**
        * Added new multi-input `-filter_complex` recipes: **2x2 video grid _(mosaic)_** via `xstack` and **crossfade transition** via `xfade`.
        * Added input scaling example to side-by-side `hstack` recipe, and scaled-down PiP `overlay` recipe.

??? success "Updates/Improvements"
    - [x] **FFhelper:**
        * Renamed `DEFAULT_TIMEOUT` to `DEFAULT_TIMEOUT_REQUESTS`, now overridable via environment variable.
        * Applied subprocess timeout to all internal FFmpeg subprocess calls and download adapter.
    - [x] **Core:**
        * Used `typing.Self` for fluent `formulate`/`probe_stream` return types.
        * Bumped Ruff `target-version` to `py311` and applied `ruff format` across sources, tests and README.
    - [x] **Packaging:**
        * Added Poetry `version` field and `poetry.lock` to `pyproject.toml`.
        * Bumped version to `0.2.8`.
    - [x] **CI/CD:**
        * Updated Python CI matrix to `3.11`–`3.14` across GitHub Actions, Azure Pipelines, and AppVeyor.
        * Bumped `actions/checkout` and `actions/setup-python` to `v7`.
        * Pinned `opencv-python` below `5` in Azure Pipelines installs.
    - [x] **Maintenance:**
        * Enforced LF line endings project-wide via `.gitattributes`.
        * Ignored `cover/` and `/temp` directories.
    - [x] **Tests:**
        * Added coverage for `check_sp_output` edge cases including timeout handling.
        * Added multi-input composite output size and frame-count tests (`hstack`, `overlay`, `xstack`, `xfade`, `-map`).
        * Added regression test for multi-input primary metadata scoping to input 0.
    - [x] **Docs:**
        * Updated supported Python versions to `3.11+`.
        * Updated Citation to v0.2.7 release.
        * Updated webcam link to use custom demuxer anchor.
        * Added links to new 2x2 grid and crossfade recipes in README.
        * Clarified `xfade` input requirements _(constant-frame-rate, matching timebase via `settb=AVTB`)_ in multi-input recipe.
        * Added note to use `output_frames_resolution` instead of `source_video_resolution` for OpenCV `VideoWriter()` frame size.

??? danger "Breaking Updates/Changes"
    * **Core:**
        - [x] :skull_crossbones: **Minimum Python version raised to `3.11+`.** Python `3.10` (EOL) is no longer supported and has been dropped from all CI/CD pipelines and package metadata.
    * **FFhelper:**
        - [x] :warning: `DEFAULT_TIMEOUT` constant renamed to `DEFAULT_TIMEOUT_REQUESTS`.

??? bug "Bug-fixes"
    - [x] **Sourcer:**
        * Fixed multi-input filtergraph metadata probing only including first input, causing composite outputs (`hstack`, `xstack`, `overlay`) to report wrong `output_frames_resolution` and yield corrupted frames.
        * Fixed `-vf`/`-filter_complex`/`-map` leaking into per-source probes of multi-input `Sourcer`.
        * Fixed primary `source_*` metadata picking streams from other inputs with a nonzero default stream index; now always describes input 0.
        * Fixed extra multi-input sources (e.g. camera indexes) being passed unresolved with `-f auto` in combined filtergraph probe.
    - [x] **FFdecoder:**
        * Fixed `-map` not forwarded to Sourcer when probing multi-input sources.
        * Fixed multi-input pipelines (e.g. `xfade`) being truncated to first input's frame count; now decodes until EOF.
        * Fixed extra multi-input sources not using their resolved device path/demuxer in the FFmpeg pipeline.
    - [x] **FFhelper:**
        * Fixed `check_sp_output` hanging indefinitely on frozen FFmpeg streams.
    - [x] **Docs:**
        * Fixed missing leading slash in announcement link URL.
        * Fixed "Depreciation" → "Deprecation" typo in installation notes.
    - [x] **CI:**
        * Fixed `test_FFdecoder_params` sizing OpenCV `VideoWriter()` from `source_video_resolution`, causing frame size mismatch errors with filtergraphs like `hstack`.

??? question "Pull Requests"
    * PR #72
    * PR #71
    * PR #67

&nbsp;

&nbsp;

## v0.2.7 (2026-04-20)

??? new "New Features"
    - [x] **FFdecoder:**
        * Added **Multi-input source list support** in both `FFdecoder` and `Sourcer`, enabling simultaneous decoding from multiple input streams (e.g., multiple RTSP sources).
        * Added **Async per-frame metadata extraction** via FFmpeg's `showinfo` filter, exposing frame number, PTS time, and keyframe info per decoded frame.
        * Added **Fast luma-only (`-extract_luma`) YUV decoding**, slicing the Y-plane directly from YUV/NV bytestreams into a 2D `uint8` ndarray.
            * 💬 Bypasses FFmpeg colorspace conversion for a significant speed boost over `frame_format="gray"`.

??? success "Updates/Improvements"
    - [x] **Core:**
        * Added official support for Python `3.12.x` and `3.13.x` legacies.
        * Modernized codebase with type annotations across core source files and tests, adopting idiomatic Python 3.10+ style.
    - [x] **Packaging:**
        * Migrated packaging from `setup.py` to `pyproject.toml`, including metadata, dependencies, classifiers, and project URLs.
    - [x] **Tooling:**
        * Adopted **Ruff** project-wide for linting and formatting, replacing `flake8`/`black`.
    - [x] **CI/CD:**
        * Upgraded Linux runner from `ubuntu-20.04` to `ubuntu-22.04`/`ubuntu-latest`.
        * Updated Python CI matrix to `3.10`–`3.13` across GitHub Actions, Azure Pipelines, and AppVeyor.
        * Migrated Codecov uploader to new CLI (`cli.codecov.io`) with `--fail-on-error`.
        * Pinned GitHub Actions to latest `checkout`, `setup-python`, and `codecov` action versions.
        * Bumped docs deployer Python to `3.11`; replaced legacy `mkdocstrings`.
    - [x] **Docs:**
        * Restructured Installation guide with dedicated Poetry install instructions.
        * Added new recipes: multi-input source configurations, per-frame metadata extraction, YUV grayscale fast-path, YUV420p performance tip, and Input/Output Seeking methods with pros/cons.
        * Updated contributions guide to reference Ruff instead of flake8/black.
        * Updated README with keyframe decoding and VFR sync recipe links.
        * Improved docs formatting and nav: OS icons in install tabs, HW-acceleration limitation section, transcode recipe clarity fixes.
        * Updated Citation and Zenodo badge to v0.2.6 DOI.

??? danger "Breaking Updates/Changes"
    * **Core:**
        - [x] :skull_crossbones: **Minimum Python version raised to `3.10+`.** Python `3.8` and `3.9` are no longer supported and have been officially dropped from all CI/CD pipelines and package metadata.

??? bug "Bug-fixes"
    - [x] **FFhelper:**
        * Fixed `StopIteration` crash in `get_supported_demuxers` when FFmpeg `-demuxers` output lacks the expected `--` separator line; now returns an empty list with a warning instead of raising.
        * Fixed regex expression bugs in `get_supported_demuxers`: simplified regex, corrected multi-line output handling, and fixed comma-within-demuxer-name stripping.
    - [x] **Sourcer:**
        * Fixed incorrect `param` name in `Sourcer.retrieve_metadata` docstring.
    - [x] **CI:**
        * Fixed `output_filename` → `output` parameter name in WriteGear API test calls to match upstream API changes.
    - [x] **Docs:**
        * Fixed asset paths and typos in recipe and reference documentation pages.
        * Fixed duplicate `pymdownx.magiclink` extension entry in MkDocs config.

??? question "Pull Requests"
    * PR #65
    * PR #64
    * PR #63
    * PR #61
    * PR #60
    * PR #59

&nbsp;

&nbsp;

## v0.2.6 (2024-07-08)

??? new "New Features"
    - [x] **FFdecoder:**
        * Introduced a new optional `-disable_ffmpeg_window` boolean parameter.
	        * 💬 Prevents the FFmpeg command line window from appearing by applying the `DETACHED_PROCESS` flag to the subprocess FFmpeg pipeline when building `.exe` files on Windows in silent (`verbose=False`) mode.
	- [x] **Sourcer:**
		* Added new parameters to metadata to accurately display video orientation.
            * Added `source_video_orientation` parameter (default `0.0`).
            * Added `output_orientation` parameter (default `0.0`).
    - [x] **FFHelper:**
        * Added support for SRTP/RTSPS in `is_valid_url` function.
            * Enhanced `is_valid_url` method to support both RTP/RTSP and SRTP/RTSPS protocols.
            * 💬 SRTP/RTSPS extends RTSP/RTP to encrypt video/audio data using ciphers like AES with a 128-bit key.
    - [x] **Core:**
        * Added official support for Python `3.11.x` legacies.
            * Added Python-3.11 support across CI/CD configurations.
            * Added Python-3.11 to setup.py metadata.
    - [x] **Docs:** 
        * Added context and detailed instructions for Input and Output Seeking methods.
            * Introduced `Input Seeking` and `Output Seeking` sections with pros, cons, and usage examples.
            * Added warning about using output seeking with filters for accuracy.
        * Added new `tables` markdown extension for improved table formatting.
        * Added documentation for the new optional `-disable_ffmpeg_window` boolean parameter.
        * Added `unrecognized_links: ignore` to `mkdocs.yml` to minimize logging during validation.
        * Added new features to `mkdocs.yml` related to `navigation`, `content`, and `toc`.

??? success "Updates/Improvements"  
    - [x] FFdecoder:
        * Changed process termination from `kill()` to `terminate()` if the process is still running, to ensure graceful shutdown.
   	        * 💬 The `terminate()` method sends the `SIGTERM` signal to a process, which typically allows for a graceful shutdown. On Unix, this uses the `SIGTERM` signal, while on Windows, it uses `TerminateProcess()`.
    - [x] FFhelper:
		* Improved regex pattern in `get_supported_demuxers` method.
            * Simplified regex search for demuxers and handled multi-line output correctly.
            * Improved output extraction logic to handle commas within demuxer names.
    - [x] Sourcer:
        * Updated `extract_resolution_framerate` method to also return video orientation.
            * Added new regex pattern and filter for accurate video orientation extraction.
    - [x] Setup:
        * Updated patch for `long_description`.
        * Bumped version to `0.2.6`.
	- [x] Maintenance: 
		* Refactored logging messages and code comments for better readability and maintainability.
        * Simplified conditional check using short-circuiting.
    - [x] Docs:
		* Updated `mkdocs.yml` to improve overall documents structure and readability
            * Set the default version of the documentation to 'latest'.
            * Set `edit_uri` for GitHub edit links to facilitate easier contributions.
            * Replaced deprecated `materialx` with supported `extensions` emoji generator.
            * Enhanced the active tab fonts with `font-weight: bold` in `custom.css`.
            * Updated LinkedIn URL.
            * Removed Twitter section from help and site metadata.
            * Migrated to Google Analytics 4.
            * Enabled `line_spans: __span` and `pygments_lang_class: true` parameters in `pymdownx.highlight` markdown extension.
            * Enabled `normalize_issue_symbols: true` in `pymdownx.magiclink` markdown extension.
        * Updated the Zenodo badges and the BibTeX entry to reflect recent changes.
        * Included GitHub sponsors in `FUNDING.yml`.
        * Removed deprecated Gitter community chat sidecard.
    - [x] CI:
        * Updated paths to ignore additional files and types in CI/CD Pipelines and Codecov:
            * Included `*.html`, `*.js`, `*.css`, `mkdocs.yml`, `README.md` to ignore list.
        * Changed runner from `ubuntu-latest` to `ubuntu-20.04` in GitHub Actions.
        * Updated dependencies in `docs_deployer.yml` for better readability.
        * Modified Mike deploy commands to use `--alias-type=copy` instead of deprecated `--no-redirect`.
        * Removed unsupported darwin platform from `test_FFdecoder_params` test.

??? danger "Breaking Updates/Changes"
    * **Core:**
        - [x] :skull_crossbones: Ended support for Python `3.7.x` legacies.
            * Increased `python_requires` to `3.8` and above in setup.py.
            * Removed Python `3.7` from setup.py metadata.
            * Removed Python `3.7` support from CI/CD pipelines.

??? bug "Bug-fixes"
    - [x] FFdecoder API:
        * Fixed regex expression bugs in `get_supported_demuxers` method.
    - [x] CI:
        * Fixed Assertion error with WriteGear API.

??? question "Pull Requests"
    * PR #53
    * PR #52
    * PR #51
    * PR #49

&nbsp; 

&nbsp; 

## v0.2.5 (2023-01-11)

??? new "New Features"
    - [x] **FFdecoder:**
        * Added OpenCV compatibility patch for YUV pixel-formats.
            * Implemented new patch for handling YUV pixel-formats(such as `YUV420p`, `yuv444p`, `NV12`, `NV21` etc.) for exclusive compatibility with OpenCV APIs.
                * **Note:** Only YUV pixel-formats starting with `YUV` and `NV` are currently supported.
            * Added new `-enforce_cv_patch` boolean attribute for enabling OpenCV compatibility patch.
	- [x] **Sourcer:**
		* Added Looping Video support.
			* Now raw-frame numbers revert to null(`None`) whenever any looping is defined through filter(such as `-filter_complex "loop=loop=3:size=75:start=25"`) or prefix(`"-ffprefixes":["-stream_loop", "3"]`).
    - [x] **Docs:** 
        * Added YUV frames example code for `Capturing and Previewing BGR frames from a video file` recipe.
		* Added YUV frames example code for `Transcoding video using OpenCV VideoWriter API recipe.
		* Added YUV frames example code for `Transcoding lossless video using WriteGear API recipe.
		* Added new CUVID-accelerated Hardware-based Video Decoding and Previewing recipe.
		* Added new CUDA-accelerated Hardware-based Video Decoding and Previewing recipe.
		* Added new CUDA-accelerated Video Transcoding with OpenCV`s VideoWriter API recipe.
		* Added new CUDA-NVENC-accelerated Video Transcoding with WriteGear API recipe both for consuming BGR and NV12 frames.
		* Added new CUDA-NVENC-accelerated End-to-end Lossless Video Transcoding with WriteGear API recipe which is still WIP(💬confirmed with a GIF from tenor).
		* Added new Capturing and Previewing frames from a Looping Video recipe using `-stream_loop` option and `loop` filter.
		* Added docs for `-enforce_cv_patch` boolean attribute in `ffparam` dictionary parameter.
		* Added new python dependency block for recipes.
		* Reflected new OpenCV compatibility patch for YUV pixel-formats in code.
		* Added new `content.code.copy` and `content.code.link` features.

??? success "Updates/Improvements"  
    - [x] FFhelper:
		* Replaced depreciating `Retry` API from `requests.packages` with `requests.adapters`.
	- [x] Maintenance: 
		* Replaced `raw.github.com` links with GitLab and GH links.
		* Removed unused code.
        * Updated log message.
    - [x] CI:
        * Updated `test_FFdecoder_params` unittest to include `with` statement access method.
		* Updated `test_frame_format` test to include `-enforce_cv_patch` boolean attribute.
		* Updated `test_source` to test looping video support.
    - [x] Setup:
        * Removed unused imports and patches.
        * Bumped version to `0.2.5`.
    - [x] Docs:
		* Updated Limitation: Bottleneck in Hardware-Accelerated Video Transcoding performance with Real-time Frame processing passage.
		* Updated and corrected docs hyperlinks in index.md and ReadMe.md
		* Update Zenodo Badge and BibTex entry.
		* Updated `Readme.md` banner image URLs.
		* Updated md-typeset text font size to `.75rem`.
		* Updated text and admonitions.
		* Updated recipe assumptions.
		* Updated `Readme.md` GIF URLs.
		* Updated abstract text in recipes.
        * Updated `changelog.md`.
		* Updated recipe code.
		* Removed old recipes.

??? bug "Bug-fixes"
    - [x] FFdecoder API:
        * Fixed Zero division bug while calculating `raw_bit_per_component`.
	- [x] FFhelper:
		* Fixed response.headers returning `content-length` as Nonetype since it may not necessarily have the Content-Length header set.
  			* **Reason:** The response from gitlab.com  contains a Transfer-Encoding field as `'Transfer-Encoding': 'chunked'`, which means data is sent in a series of chunks, so the Content-Length header is emitted. More info: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Transfer-Encoding#Directives
    - [x] Docs:
        * Fixed https://github.com/badges/shields/issues/8671 badge issue in README.md
		* Removed depreciated text.
        * Fixed several typos in docs.
    - [x] CI:
        * Added fix for codecov upload bug (https://github.com/codecov/codecov-action/issues/598).
            * Updated `codecov-action` workflow to `v3.
            * Added new `CODECOV_TOKEN` GitHub secret.

??? question "Pull Requests"
    * PR #37

&nbsp; 

&nbsp; 

## v0.2.4 (2022-10-07)

??? new "New Features"
    - [x] **FFdecoder API:**
        * Implemented new comprehensive support for both discarding key default FFmpeg parameters from Decoding pipeline simply by assigning them `null` string values, and concurrently using values extracted from Output Stream metadata properties _(available only when FFmpeg filters are defined)_ for formulating pipelines.
            * Added `null` string value support to `-framerate` and `-custom_resolution` attributes, as well as `frame_format` parameter for easily discarding them.
            * Re-Implemented calculation of rawframe pixel-format.
                * Reconfigured default rawframe pixel-format, Now rawframe pixel-format will always default to `source_video_pixfmt` with `frame_format="null"`.
                * Now with `frame_format` parameter value either "null" or invalid or undefined, rawframe pixel-format value is taken from `output_frames_pixfmt` metadata property extracted from Output Stream (available only when filters are defined). If valid `output_video_resolution`  metadata property is found then it defaults to default pixel-format(calculated variably).
                * With `frame_format="null"`, `-pix_fmt` FFmpeg parameter will not be added to Decoding pipeline.
            * Re-Implemented calculation of rawframe resolution value.
                * Now with `-custom_resolution` dictionary attribute value either "null" or invalid or undefined, rawframe resolution value is first taken from `output_video_resolution` metadata property extracted from Output Stream (available only when filters are defined), next from `source_video_resolution` metadata  property(extracted from Input Source Stream). If neither `output_video_resolution` nor `source_video_resolution` valid metadata properties are found then `RuntimeError` is raised.
                * With `-custom_resolution` dictionary attribute value "null", `-s/-size` FFmpeg parameter will not be added to Decoding pipeline.
            * Re-Implemented calculation of output framerate value.
                * Now with `-framerate` dictionary attribute either null or invalid or undefined, output framerate value is first taken from `output_video_framerate` metadata property extracted from Output Stream (available only when filters are defined), next from `source_video_framerate` metadata  property(extracted from Input Source Stream). If neither `output_video_resolution` nor `source_video_framerate` valid metadata properties are found then `RuntimeError` is raised.
                * With `-framerate` dictionary attribute value "null", `-r/-framerate` FFmpeg parameter will not be added to Decoding pipeline.
        * Implemented passing of simple `-vf` filters, complex `-filter_complex` filters, and pre-headers(via `-ffprefixes`) directly to Sourcer API's `sourcer_params` parameter for probing Output Stream metadata and filter values.
    - [x] **Sourcer API:**
        * Implemented new comprehensive approach to handle `source_demuxer` parameter w.r.t  different `source` parameter values.
            * The `source_demuxer` parameter now accepts "auto" as its value for enabling Index based Camera Device Capture feature in Sourcer API.
            * Sourcer API auto-enforces `source_demuxer="auto"` by default, whenever a valid device index (uses `validate_device_index` method for validation) is provided as its `source` parameter value.
                * ⚠️ Sourcer API will throw `Assertion` error if `source_demuxer="auto"` is provided explicitly without a valid device index at its `source` parameter.
            * Source API now accepts all +ve and -ve device indexes (e.g. `-1,0,1,2` etc.) to its `source` parameter, both as in integer and string of integer types as source in Index based Camera Device Capture feature.
                * Sourcer API imports and utilizes `extract_device_n_demuxer()` method for discovering and extracting all Video-Capture device(s) name/path/index present on system. 
                    * ⚠️ Sourcer API will throw `RuntimeError` on failure to identify any device.
                * Sourcer API auto verifies that the specified source device index is in range of the devices discovered. 
                    * ⚠️ Sourcer API will raise `ValueError` if value goes out of valid range.
                * Sourcer API also automatically handle -ve indexes if specified within the valid range.
                * Implemented patch to auto-add `video=` suffix to selected device name before using it as video source on Windows OSes.
                * Added patch for handling dictionary of devices paths(with devices names as values) and log messages on Linux Oses.
                * Added `copy` import for shallow copying various class parameters.
            * Implemented new Support for additional FFmpeg parameters and Output metadata.
                * Added three new metadata properties: `output_video_resolution`, `output_video_framerate`, `output_frames_pixfmt` for handling extracted Output Stream values, whenever additional FFmpeg parameters(such as FFmpeg filters) are defined.
                * Added support for auto-handling additional FFmpeg parameters defined by `sourcer_params` dictionary parameters.
                * Implement new separate pipeline for parsing Output Stream metadata by decoding video source using `null` muxer for few microseconds whenever additional FFmpeg parameters(such as `-vf` filters) are defined by the user.
                * Included new `metadata_output` internal parameter for holding Output Stream metadata splitted from original Sourcer Metadata extracted from new pipeline.
                * Included new `output_video_resolution`, `output_video_framerate`, `output_frames_pixfmt` internal parameters for metadata properties, whenever Output Stream Metadata available.
                * Added new `extract_output` boolean parameter to `extract_video_pixfmt` and `extract_resolution_framerate` internal methods for extracting output `pixel-format`, `framerate` and `resolution` using Output Stream metadata instead of Sourcer Metadata, whenever available.
            * Added `tuple` datatype to `sourcer_params` exception.
            * Added `dict2Args` import. 
        * Added `enumerate_devices` property object to enumerate all probed Camera Devices connected to a system names along with their respective "device indexes" or "camera indexes" as python dictionary.
        * Added new `force_retrieve_missing` parameter to `retrieve_metadata()` method for returning metadata missing in current Pipeline as `(metadata, metadata_missing)` tuple value instead of just `metadata`, when `force_retrieve_missing=True`.
        * Added various output stream metadata properties that are only available when additional FFmpeg parameters(such as filters) are defined manually, by assigning them counterpart source stream metadata property values
    - [x] **FFhelper:**
        * Implemented new `extract_device_n_demuxer()` method for discovering and extracting all Video-Capture device(s) name/path/index present on system and supported by valid OS specific FFmpeg demuxer.
            * Added support for three OS specific FFmpeg demuxers: namely `dshow` for Windows, `v4l2` for Linux, and `avfoundation` for Darwin/Mac OSes.
            * Implemented separate code for parsing outputs of python `subprocess` module outputs provided with different commands for discovering all Video-Capture devices present on system.
                * Processed `dshow` _(on Windows)_ and `avfoundation` _(on Darwin)_ demuxers in FFmpeg commands with `-list_devices true` parameters using `subprocess` module and applied various brute-force pattern matching on its output for discovering and extracting all devices names/indexes.
                * Used `v4l2-ctl` submodule command on Linux machines for listing all Video-Capture devices using `subprocess` module and applied various brute-force pattern matching on its output for discovering and extracting all devices names and true system `/dev/video` paths.
                    * Added patch for a single device with multiple `/dev/video` paths _(each for metadata, video, controls)_, where it iterates on each path to find the exact path that contains valid video stream. 
                    * Added elaborated checks for catching all possible system errors that can occur while running `v4l2-ctl` submodule command.
                    * The method will return discovered devices as list of dictionaries with device paths(`/dev/video`) as keys and respective device name as the values, instead of default list of device names.
                    * Added patch for handling Linux specific log messages.
            * Added various logging messages to notify users about all discover devices names/paths w.r.t indexes.
            * ⚠️ The `extract_device_n_demuxer` method will raise `RuntimeError` if it fails to identify any device.
            * Added various checks to assert invalid input parameters and unsupported OSes.
            * Added `machine_OS` parameter to specify OS running on the system, must be value of `platform.system()` module. If invalid the method will raise ValueError.
    - [x] **Utilities:** 
        * Added new `new validate_device_index()` method to verify if given device index is valid or not?
            * Only Integers or String of integers are valid indexes. 
            * Returns a boolean value, confirming whether valid(If `true`), or not(If `False`).
        * Added checks to support all +ve and -ve integers, both as integer and string types.
    - [x] **Docs:**
        * Added `new validate_device_index()` method and its parameters description.
        * Added `new extract_device_n_demuxer()` method and its parameters description.
        * Added Decoding Camera Devices using Indexes support docs.
            * Added `decode-camera-devices.md` doc for Decoding Camera Devices using Indexes.
                * Added `Enumerating all Camera Devices with Indexes` example doc with code.
                * Added `Capturing and Previewing frames from a Camera using Indexes` example doc with code.
            * Added Camera Device Index support docs to FFdecoder and Sourcer API params.
    - [x] **CI:**
        * Added check exception for `mandelbrot` virtual source in Sourcer API's `test_probe_stream_n_retrieve_metadata` unittest.
        * Added new `test_discard_n_filter_params` unittest for test recently added supported for both discarded parameters and filter values.

??? success "Updates/Improvements" 
    - [x] FFdecoder API:
        * Extended range of supported output frame pixel-formats. 
            * Added new pixel-formats to supported group by extending raw bits-per-component range.
        * Simplified raw frame dtype calculation based on selected pixel-format.
            * `output_frames_pixfmt` metadata property(if available) will be overridden to `rgb24`.
        * Replaced `continue` with `break` in `generateFrame()` method.
        * Improved handling of `frame_format` parameter.
    - [x] Sourcer API:
        * Simplified JSON formatting and returning values logic.
        * Updated logging messages text and position.
        * Removed redundant variable definitions.
        * Changed related internal variable names w.r.t metadata property names.
        * Replaced `os_windows` internal parameter with `machine_OS`, and changed its input from `os.name` to more flexible `platform.system()`. 
        * Removed `source_extension` internal parameter and assigned values directly.
    - [x] FFhelper:
        * Implemented more robust pattern matching for Linux machines.
        * Updated logs in `check_sp_output()` method for improving error output message.
        * Implemented "Cannot open device" v4l2-ctl command Error logs. 
    - [x] Maintenance: 
        * Bumped version to `0.2.4`.
        * Updated code comments.
    - [x] CI:
        * Updated FFdecoder API's `test_camera_capture` unittest to test new Index based Camera Device Capturing on different platforms.
            * Added various parametrize `source` and `source_demuxer` parameter data to attain maximum coverage.
            * Added `result` field to `fail` and `xfail` unittest according to parametrize data provided on different platforms.
            * Removed `pytest.mark.skipif` to support all platforms.
        * Added and updated various parametrize test data to attain maximum coverage.
        * Limited range of extracted frames, for finishing tests faster.
        * Updated unittests to reflect recent name changes.
        * Disabled capturing of stdout/stderr with `-s` flag in pytest. 
    - [x] Setup:
        * Updated description metadata. 
    - [x] Bash Script: 
        * Created undeleteable `undelete.txt` file for testing on Linux envs.
        * Updated `undelete.txt` file path.
        * Made FFmpeg output less verbose.
    - [x] Docs:
        * Updated FFdecoder  API params docs w.r.t recent changes and supported for both discarded parameters and filter values.
            * Added new admonitions to explain handling of "null" and (special-case), undefined, or invalid type values in various parameters/attributes.
            * Added new footer reference explaining the handling of Default pixel-format for `frame_format` parameter.
            * Added missing docs for `-default_stream_indexes` ffparams attribute.
        * Added docs for recently added additional FFmpeg parameter in Sourcer API's `sourcer_params` parameter.
            * Removed unsupported `-custom_resolution` sourcer_params attributes from `sourcer_params` parameter docs.
            * Removed redundant `-vcodec` and `-framerate` attributes from `sourcer_params` parameter docs.
        * Updated both basic and advanced project Index hyperlinks.
          * Moved `decoding-live-feed-devices.md` doc from basic to advanced directory.
          * Updated page navigation in `mkdocs.yml`.
        * Update announcement bar to feature Index based Camera Device Capture support.
        * Updated Project description and Key features of DeFFcode.
        * Updated README.md with latest information.
        * Updated `source` and `source_demuxer` param doc.
        * Updated Hardware-Acceleration docs.
            * Updated Hardware-Accelerated Video Decoding and Transcoding docs to inform users about DeFFcode generated YUV frames not yet supported by OpenCV and its APIs.
        * Updated recipes docs to reflect recent changes in APIs. 
        * Updated parameter docs to reflect recent name changes.
        * Updated parameters/attributes introductory descriptions.
        * Updated various parametrize data to attain maximum coverage. 
        * Updated Zenodo badge and the BibTeX entry.
        * Updated method description texts and logging messages.
        * Update title headings, icons and admonition messages.
        * Updated code comments.
        * Updated `changelog.md`.


??? danger "Breaking Updates/Changes"
    * **API:**
        - [x] :skull_crossbones: Implemented new Index based Camera Device Capture feature (Similar to OpenCV), where the user just have to assign device index as integer _(`-n` to `n-1`)_ in source parameter of DeFFcode APIs to directly access the given input device in few seconds.
    * **FFdecoder API**
        - [x] :skull_crossbones: Unsupported dtype pixel-format always defaults to `rgb24`.
    * **Sourcer API:**
        - [x] :skull_crossbones: Renamed `output_video_resolution` metadata property to `output_frames_resolution`.
        - [x] :skull_crossbones: Renamed `output_video_framerate` metadata property to `output_framerate`.

??? bug "Bug-fixes"
    - [x] FFdecoder API:
        * Removed redundant dummy value for `output_frames_pixfmt` metadata property.
        * Fixed critical KeyError bug arises due to missing output metadata properties.
            * Enforced `force_retrieve_missing` parameter in Sourcer API's `retrieve_metadata()` method for returning metadata missing in current Pipeline as `(metadata, metadata_missing)` tuple value instead of just `metadata`.
            * Added new `missing_prop` internal class variable for handling metadata properties missing,  received from Sourcer API.
            * Moved `ffdecoder_operational_mode` to missing metadata properties that cannot be updated but are read only.
            * Added missing metadata properties to metadata class property object for easy printing along with other metadata information.
            * Implemented missing metadata properties updation via. overridden metadata class property object.
                * Added `counterpart_prop` dict to handle all counterpart source properties for each missing output properties.
                * Implemented missing output properties auto-updation w.r.t counterpart source property.
                * Added separate case for handling only missing metadata properties and notifying user about counterpart source properties.
        * Fixed source metadata properties update bug causing non-existential missing metadata properties to be added to source metadata properties dictionary along with source metadata property.
            * Replaced `update()` calling  on `value` dict directly with explicitly assigning values to source metadata properties dictionary.
            * Simplified `missing_prop` validation.
            * Removed unwanted `continue` in middle of loop.
        * Remove unusable exclusive `yuv` frames patch.
        * Fixed `KeyError` bug arises due to wrong variable placement.
        * Fixed `approx_video_nframes` metadata property check.
        * Fixed `av_interleaved_write_frame(): broken pipe` warning bug by switching `process.terminate()` with `process.kill()`.
        * Fixed `AttributeError` bug caused due to typo in logger.
    - [x] FFhelper:
        * Fixed `check_sp_output()` method returning Standard Error (stderr) even when Nonetype.
        * Fixed logger requiring `utf-8` decoding.
        * Fixed missing `force_retrieve_stderr` argument to `check_sp_output` in `extract_device_n_demuxer` method on Linux platforms.
        * Fixed logger message bug. 
    - [x] Utils: 
        * Fixed logger name typo.
    - [x] Maintenance:
        * Fixed hyperlinks to new GitHub's form schemas. 
        * Fixed typos in logs messages.
        * Removed redundant code.
        * Updated code comments.
    - [x] Setup:
        * Rearranged `long_description` patches to address unused patch bug.
    - [x] Bash Script:
        * Fixed `chattr: No such file or directory` bug.
    - [x] CI:
        * Fixed missing `lavfi` demuxer for `mandelbrot` virtual source in Sourcer API's `test_probe_stream_n_retrieve_metadata` unittest.
        * Fixed missing `ffparams` parameter bug in `test_discard_n_filter_params()` unittest.
        * Fixed `test_camera_capture` test.
        * Removed redundant similar `ValueError` checks.
        * Fixed typo in pytest arguments.
        * Fixed missing arguments.
    - [x] Docs:
        * Fixed invalid hyperlinks in ReadMe.md
        * Fixed bad formatting and context.
        * Fixed typos in code comments.
        * Fixed several typos in docs.

??? question "Pull Requests"
    * PR #29
    * PR #32

&nbsp; 

&nbsp; 

## v0.2.3 (2022-08-11)

??? new "New Features"
    - [x] **Docs:**
        * Added Zenodo Bibtex entry and badge in docs for easy citation.
        * Added new `<div>` tag bounding-box style to the Static FFmpeg binary download links in FFmpeg Installation Doc for better accessibility.
    - [x] **Maintenance:** 
        * Switched to new Issue GitHub's form schema using YAML:
            * Added new `bug_report.yaml` Issue GitHub's form schema for Bug Reports.
            * Added new `idea.yaml` Issue GitHub's form schema for new Ideas.
            * Added new `question.yaml` Issue GitHub's form schema for Questions.
            * Deleted old depreciated markdown(`.md`) files.
            * Polished forms.

??? success "Updates/Improvements"  
    - [x] Maintenance: 
        * Added new patterns to `.gitignore` to ignore vim files.
    - [x] CI:
        * Updated `test_FFdecoder_params` unittest to include `with` statement access method.
    - [x] Setup:
        * Added new patches for using README.md text as `long_description` metadata.  
            * Implemented new patch to remove GitHub README UI specific text.
        * Simplified multiple `str.replace` to chained `str.replace` of better readability.
        * Bumped version to `0.2.3`.
    - [x] Docs:
        * Updated recipes to include `with` statement access method.
            * Updated existing recipes to include `with` statement access method in FFdecoder APIs.
            * Included new example code of accessing RGB frames using `with` statement access method.
            * Updated Recipe title to "Accessing RGB frames from a video file" across docs.
        * Included warning admonition for advising users to always use `trim` with `reverse` filter.
        * Updated docs text font to `Libre Franklin`.
        * Updated method description texts and logging messages.
        * Update icons and admonition messages.
        * Updated code comments.
        * Updated `changelog.md`.

??? bug "Bug-fixes"
    - [x] FFdecoder API:
        * Fixed Context Manager methods.
            * Fixed `__enter__` method returning class instance instead of formulating pipeline.
            * Fixed `__exit__` method calling wrong non-existent method.
    - [x] Setup:
        * Fixed missing `comma(,)` in keywords metadata.
        * Fixed bug in patch string.
    - [x] Docs:
        * Fixed typos in code comments.
        * Fixed several typos in docs.

??? question "Pull Requests"
    * PR #26

&nbsp; 

&nbsp; 

## v0.2.2 (2022-08-09)

??? new "New Features"
    - [x] **Sourcer API:**
        * Added support for `-ffprefixes` attribute through Sourcer API's `sourcer_param` dictionary parameter _(similar to FFdecoder API)_.
    - [x] **FFdecoder API:** 
        * Added new `output_frames_pixfmt` metadata property to preview and handle output frames pixel-format.
    - [x] **Docs:**
        * Added separate "Basic" and "Advanced" Recipes markdowns files with self-explanatory text, related usage code, asset _(such as images, diagrams, GIFs, etc.)_, and UI upgrades for bringing standard quality to visual design. 
        * Added separate `index.md` for Basic and Advanced Recipes with introductory text and curated hyperlinks for quick references to various recipes _(separated with sub-categories "Decoding", "Transcoding", and "Extracting Video Metadata")_.
        * Added related admonitions to specify python dependencies as well as other requirements and relevant information required for each of these recipes.
        * Added new Basic Decoding Recipes:
            * Added Decoding Video files with various pixel formats recipes.
            * Added Decoding Live Feed Devices recipes with `source_demuxer` FFdecoder API parameter.
            * Added Decoding Image sequences recipes supporting Sequential, Glob pattern , Single (looping) image.
            * Added Decoding Network Streams recipes.
        * Added new Basic Transcoding Recipes:
            * Added Transcoding Live frames recipes with OpenCV and WriteGear.
            * Added Transcoding Live Simple Filtergraphs recipes with OpenCV.
            * Added Saving Key-frames as Image recipes with different image processing libraries.
        * Added new Basic Extracting Video Metadata Recipes:
            * Added Extracting Video Metadata recipes with FFdecoder and Sourcer APIs.
        * Added new Advanced Decoding Recipes:
            * Added Hardware-Accelerated Video Decoding recipe using NVIDIA's H.264 CUVID Video-decoder(`h264_cuvid`).
            * Added Decoding Live Virtual Sources recipes with many test patterns using `lavfi` input virtual device.
        * Added new Advanced Decoding Recipes:
            * Added lossless Hardware-Accelerated Video Transcoding recipe with WriteGear API.
            * Added Transcoding Live Complex Filtergraphs recipes with WriteGear API.
            * Added Transcoding Video Art with Filtergraphs recipes with WriteGear API for creating real-time artistic generative video art using simple and complex filtergraphs.
        * Added new Advanced Updating Video Metadata Recipes:
            * Added Updating Video Metadata recipes with user-defined as well as source metadata in FFdecoder API.
        * Added new dark and light theme logo support.
        * Added new recipes GIF assets to `gifs` folder.
        * Added new dark logo `deffcode-dark.png` asset to `images` folder.
        * Added new `ffdecoder.png` and `sourcer.png` Image assets to `images` folder.
        * Added new `navigation.tabs` feature.
        * Added Material Announcement-Bar notifying recent changes.

??? success "Updates/Improvements"  
    - [x] Sourcer API:
        * Implemented new validation checks to ensure given `source` has usable video stream available by checking availability of either `video bitrate` or both `frame-size` and `framerate`_ properties in the source metadata.
        * Improved `extract_resolution_framerate` method for making framerate extraction more robust by falling back to extracting `TBR` value when no framerate value available in the source metadata.
    - [x] FFdecoder API:
        * Updated `metadata` property object to validate and override source metadata properties directly by overloading same property object before formulating Frames Decoder Pipeline:
            * Implemented validation checks to verify each validate manually assigned source metadata property against specific datatype before overriding.
            * Updated logging to notify invalid datatype values when assigned through `metadata` property object.
            * Added support for overriding `source_video_resolution` source metadata property to control frame-size directly through metadata.
            * Added support for overriding `output_frames_pixfmt` metadata attribute to be used as default pixel-format, when `frame_format` parameter value is None-type.
            * Improved handling of source metadata keys in metadata property object.
        * Updated `metadata` property object to handle and assign User-defined metadata directly by overloading the same property object:
            * Added new internal `user_metadata` class variable to handle all User-defined metadata information separately.            
            * FFdecoder API's `metadata` property object now returns User-defined metadata information merged with Source Video metadata.
            * Added `tuple` value warning log to notify users `json` module converts Python `tuples` to JSON `lists`.
        * Improved logic to test validity of `-custom_resolution` attribute value through `ffparams` dictionary parameter.
        * Improved handling of FFmpeg pipeline framerate with both user-defined and metadata defined values.
        * Added `tuple` to exception in datatype check for `ffparams` dictionary parameter.
        * Added datatype validation check for `frame_format` parameter.
        * Improved handling of `-framerate` parameter. 
    - [x] Maintenance:
        * Reformatted all Core class and methods text descriptions:
            * Rewritten introductory each API class description.
            * Moved reference block from `index.md` to class description.
            * Fixed missing class and methods parameter description.
            * Fixed typos and context in texts.
            * Reformatted code comments.
        * Simplified `for` loop with `if` condition checking in metadata property object.
        * Updated logging comments.
    - [x] Setup:
          * Updated project description in metadata.
          * Bumped version to `0.2.2`.
    - [x] Docs:
        * Updated Introduction doc:
            * Added new text sections such as "Getting Started", "Installation Notes", "Recipes a.k.a Examples" and "API in a nutshell".
            * Rewritten Introduction(`index.md`) with recent Information, redefined context, UI changes, updated recipe codes, curated hyperlinks to various recipes(separated with categories), and relatable GIFs.
            * Updated spacing in `index.md` using `spacer` class within `<div>` tag and `&nbsp;`.
            * Reformatted and centered DeFFcode Introductory description.
            * Reformatted FFmpeg Installation doc and Issue & PR guidelines.
            * Updated static FFmpeg binaries download URLs in FFmpeg Installation doc.
            * Refashioned text contexts, icons, and recipes codes.
            * Updated Key Features section with reflecting new features.
        * Updated README.md:
            * Updated README.md w.r.t recent changes in Introduction(`index.md`) doc.
            * Simplified and Reformatted text sections similar to Introduction doc. 
            * Imported new "Contributions" and "Donations" sections from VidGear docs.
            * Added collapsible text and output section using `<summary>` and `<detail>` tags.
            * Added experimental note GitHub blockquote to simulate admonition in README.md.
            * Removed tag-line from README.md and related image asset.
            * Simplified and Grouped README URL hyperlinks.
            * Removed Roadmap section.
        * Updated Recipes docs:
            * Revamped DeFFcode Introduction `index.md` with new Information, Context and UI changes, Updated example codes and hyperlinks.
            * Updated Announcement Bar to fix `announcement_link` variable and text.
            * Updated footer note to notify users regarding `tuple` value warning in FFdecoder API.
            * Rewritten recipes w.r.t breaking changes in APIs.
        * Updated Reference docs:
            * Completely revamped API's parameter reference docs.
            * Added new Functional Block Diagrams to FFdecoder and Sourcer API References.
            * Rewritten and Reformatted FFdecoder and Sourcer API's parameter reference docs with new information w.r.t recent changes.
            * Implemented new admonitions explaining new changes, related warnings/errors, usage examples etc.
            * Removed redundant `advanced.md` and `basic.md` docs.
            * Added new abstracts to FFhelper and Utils docs.
        * Updated docs site navigation and titles:
            * Reformatted `index.md` and `installation/index.md`.
            * Renamed `help/index.md` to `help/help.md`.
            * Moved basic and advanced recipes from `example` to `recipes` folder.
            * Imported "Donations" sections from VidGear docs to `help.md`.
            * Added updated page-title and navigation hyperlinks in `mkdocs.yml` to new markdown files incorporated recently.
            * Updated internal navigation hyperlinks in docs and removed old redundant file links.
        * Updated docs UI:
            * Added custom `spacer` class in CSS for custom vertical spacing.
            * Imported new "New", "Advance", "Alert", "Danger" and "Bug" admonitions custom CSS UI patches from vidgear.
            * Updated all admonitions icons with new custom icon SVG+XML URLs.
            * Reformatted `custom.css` and added missing comments.
            * Updated docs fonts:
                * Updated text font to `Heebo`.
                * Updated code font to `JetBrains Mono`.
            * Updated primary and accent colors:
                * Updated primary light color to `light green`.
                * Updated primary dark color to `amber`.
                * Updated accent light color to `green`.
                * Updated accent dark color to `lime`.
            * Replaced admonitions with appropriate ones.
            * Changed Color palette toggle icons.
            * Updated icons in title headings.
        * Updated admonitions messages.
        * Updated `changelog.md`.
    - [x] CI:
        * Pinned `jinja2` version to `<3.1.0`, since `jinja2>=3.1.0` breaks mkdocs (mkdocs/mkdocs#2799).
        * Updated unittests w.r.t recent changes in APIs: 
            * Updated `test_frame_format` unittest to include manually assign output pixel-format via `metadata` property object.
            * Updated `test_metadata` unittest to include new `checks` parameter to decide whether to perform Assertion test on assigned `metadata` properties in FFdecoder API.
            * Added new parametrize attributes in `test_metadata` and `test_seek_n_save` unittests to cover every use-cases.
            * Replaced `IOError` with `ValueError` in Sourcer API unittests.
        * Updated `test_metadata` unittest to verify `tuple` value warning.
        * Updated unittests to increase code coverage significantly.
        

??? danger "Breaking Updates/Changes"
    * **Sourcer API:**
        - [x] :skull_crossbones: Sourcer API's  `retrieve_metadata()` method now returns parsed metadata either as JSON string or dictionary type.
            * Added new `pretty_json` boolean parameter to `retrieve_metadata()`, that is when `True`, returns metadata formatted as JSON string instead of default python dictionary.
        - [x] :skull_crossbones: Changed `IOError` to `ValueError` in Sourcer API, raised when source with no decodable audio or video stream is provided.
    * **FFdecoder API:**
        - [x] :skull_crossbones: Rename `extraparams` dictionary parameter to `ffparams` in FFdecoder API. 
        - [x] :skull_crossbones: The `source` metadata value cannot be altered through `metadata` property object in FFdecoder API. 
        - [x] :skull_crossbones: Removed `-ffpostfixes` attribute support from `ffparams` dictionary parameter in FFdecoder API, since totally redundant in favor of similar `-ffprefixes` and `-clones` attributes.

??? bug "Bug-fixes"
    - [x] FFdecoder API:
        * Fixed `metadata` property object unable to process user-defined keys when any source metadata keys are defined.
        * Fixed `TypeError` bug with string type `-framerate` parameter values.
    - [x] Sourcer API:
        * Fixed Sourcer API throws `IOError` for videos containing streams without both source bitrate and framerate defined _(such as from `lavfi` input virtual device)_.
        * Fixed `AttributeError` bug due to typo in variable name.
    - [x] CI:
        * Fixed support for newer mkdocstring version in DeFFcode Docs Deployer workflow.
            * Added new `mkdocstrings-python-legacy` dependency.
            * Replaced `rendering` variable with `options`.
            * Removed pinned `mkdocstrings==0.17.0` version.
            * Removed redundant variables.
        * Updated `test_metadata` unittest to fix `AssertionError` Bug.
    - [x] Docs:
        * Fixed some admonitions icons not showing bug using `!important` rule in CSS.
        * Fixed `404.html` static page not showing up.
        * Fixed invalid internal navigation hyperlinks and asset paths.
        * Removed `quote/cite/summary` admonition custom UI patches.
        * Removed redundant information texts.
        * Fixed typos in code comments.
        * Fixed typos in example code.
        

??? question "Pull Requests"
    * PR #23

&nbsp; 

&nbsp; 

## v0.2.1 (2022-07-14)

??? new "New Features"
    - [x] **Sourcer API:**
        * Implemented support for extracting metadata from live input devices/sources.
        * Added new `source_demuxer` and `forced_validate` parameters to `validate_source` internal method.
        * Implemented logic to validate `source_demuxer` value against FFmpeg supported demuxers.
        * Rearranged metadata dict.
        * Updated Code comments.
    - [x] **FFdecoder API:** 
        * Implemented functionality to supported live devices by allowing device path and respective demuxer into pipeline.
        * Included `-f` FFmpeg parameter into pipeline to specify source device demuxer.
        * Added special case for discarding `-framerate` value with Nonetype.
    - [x] **CI:**
        * Added new unittest `test_camera_capture()` to test support for live Virtual Camera devices.
        * Added new `v4l2loopback-dkms`, `v4l2loopback-utils` and kernel related APT dependencies. 
    - [x] **Bash Script:**
        * Added new FFmpeg command to extract image datasets from given video on Linux envs.
        * Created live Virtual Camera devices through `v4l2loopback` library on Github Actions Linux envs. 
            * Added `v4l2loopback` modprobe command to setup Virtual Camera named `VCamera` dynamically at `/dev/video2`.
            * Added `v4l2-ctl --list-devices` command for debugging.
            * Implemented FFmpeg command through `nohup`(no hangup) to feed video loop input to Virtual Camera in the background.

??? success "Updates/Improvements"  
    - [x] Sourcer API:
        * Only either `source_demuxer` or `source_extension` attribute can be present in metadata.
        * Enforced `forced_validate` for live input devices/sources in `validate_source` internal method.
    - [x] FFdecoder API:
        * Rearranged FFmpeg parameters in pipeline.
        * Removed redundant code.
        * Updated Code comments.
    - [x] FFhelper API:
        * Logged error message on metadata extraction failure.
    - [x] CI:
        * Restricted `test_camera_capture()` unittest to Linux envs only.
        * Removed `return_generated_frames_path()` method support for Linux envs. 
        * Pinned jinja2 `3.1.0` or above breaking mkdocs. 
            * `jinja2>=3.1.0` breaks mkdocs (mkdocs/mkdocs#2799), therefore pinned jinja2 version to `<3.1.0`.
    - [x] Bash Script:
          * Updated to latest FFmpeg Static Binaries links. 
              * Updated download links to abhiTronix/ffmpeg-static-builds * hosting latest available versions.
              * Updated date/version tag to `12-07-2022`.
              * Removed depreciated binaries download links and code.
    - [x] Setup:
          * Bumped version to `0.2.1`.
    - [x] Docs:
          * Updated `changelog.md`.

??? danger "Breaking Updates/Changes"
    - [x] :skull_crossbones: **Implement support for live input devices/sources.**
        * `source` parameter now accepts device name or path.
        * Added `source_demuxer` parameter to specify demuxer for live input devices/sources.
        * Implemented Automated inserting of `-f` FFmpeg parameter whenever `source_demuxer` is specified by the user.

??? bug "Bug-fixes"
    - [x] Sourcer API:
        * Fixed Nonetype value bug in `source_demuxer` assertion logic.
        * Fixed typos in parameter names.
        * Added missing import.
    - [x] FFhelper API:
        * Logged error message on metadata extraction failure.
        * Fixed bug with `get_supported_demuxers` not detecting name patterns with commas.
        * Removed redundant logging.
    - [x] CI:
        * Fixed critical permission bug causing  `v4l2loopback` to fail on Github Actions Linux envs. 
            * Elevated privileges to `root` by adding `sudo` to all commands(including bash scripts and python commands).
            * Updated vidgear dependency to pip install from its git `testing` branch with recent bug fixes.
            * Replaced relative paths with absolute paths in unit tests.
        * Fixed WriteGear API unable to write frames due to permission errors.
        * Fixed `test_source_playback()` test failing on Darwin envs with OLD FFmpeg binaries.
            * Removed `custom_ffmpeg` value for Darwin envs.
        * Fixed various naming typos.
        * Fixed missing APT dependencies. 

??? question "Pull Requests"
    * PR #17

&nbsp; 

&nbsp; 

## v0.2.0 (2022-03-21)

??? new "New Features"
    - [x] Sourcer API:
        - **Added a new `source_audio_samplerate` metadata parameter:**
            - Re-implemented  `__extract_audio_bitrate` internal function from scratch as `__extract_audio_bitrate_nd_samplerate`.
                - Implemented new algorithm to extract both extract both audio bitrate and samplerate from given source.
                - Updated regex patterns according to changes.
            - Updated `__contains_video` and `__contains_audio` logic to support new changes.
        - **Added metadata extraction support:**
            - Added `retrieve_metadata` class method to Sourcer API for extracting source metadata as python dictionary.
                * Populated private source member values in dictionary with distinct keys.
        - Added new `-force_validate_source` attribute to Sourcer API's `sourcer_params` dict parameter for special cases.
        - Implemented check whether `probe_stream()` called or not in Sourcer API.
    - [x] FFdecoder API:
        - **Added metadata extraction and updation support:**
            - Added `metadata` property object function to FFdecoder API for retrieving source metadata form Sourcer API as dict and return it as JSON dump for pretty printing.
                * Added Operational Mode as read-only property in metadata.
            - Added `metadata` property object with `setter()` method for updating source metadata with user-defined dictionary.
                * Implemented way to manually alter metadata keys and values for custom results.
    - [x] Docs:
        * **Added new comprehensive documentation with Mkdocs:**
            - Added new image assets:
                - Added new Deffcode banner image, logo and tagline
                - Added new icon ICO file with each layer of the favicon holds a different size of the image.
                - Added new png images for best compatibility with different web browsers.
            - Added new docs files: 
                - Added new index.md with introduction to project.
                - Added new changelog.md.
                - Added license.md
                - Added new index.md with instructions for contributing in DeFFcode.
                    - Added `issue.md` with Issue Contribution Guidelines.
                    - Added `PR.md` with PR Contribution Guidelines.
                - Added new `custom.js` to add gitter sidecard support.
                - Added new `custom.css` that brings standard and quality visual design experience to DeFFcode docs.
                    - Added new admonitions `new` and `alert`.
                - Added separate LICENSE(under CC creative commons) and REAME.md for assets.
                - Added new `main.html` extending `base.html` for defining custom site metadata.
                - Added deFFcode banner image to metadata.
                - Added twitter card and metadata.
                - Added version warning for displaying a warning when the user visits any other version.
                - Added footer sponsorship block.
                - Added gitter card official JS script dist.
                - Added new custom `404.html` to handle HTTP status code `404` Not Found.
                    - Implemented custom theming with new CSS style.
                    - Added custom 404 image asset.
                - Added new `index.md` with DeFFcode Installation notes.
                    - Added info about Supported Systems, Supported Python legacies, Prerequisites, Installation instructions.
                    - Added Pip and Source Installation instructions.
                - Added new `ffmpeg_install.md` with machine-specific instructions for FFmpeg installation.
                - Added new `index.md` with different ways to help DeFFcode, other users, and the author.
                    - Added info about Starring and Watching DeFFcode on GitHub, Helping with open issues etc.
                    - Added Tweeter intent used for tweeting `#deffode` hastags easily.
                    - Added Kofi Donation link button.
                    - Added author contact links and left align avatar image.
                - Added new `get_help.md` to get help with DeFFcode.
                    - Added DeFFcode gitter community link.
                    - Added other helpful links.
            - Added new assets folders.
            - Added Basic Recipes with basic.md 
            - Added Advanced Recipes with advanced.md 
            - Added all API References. 
                - Added `mkdocstrings` automatic documentation from sources.
                - Added new `index.md` for FFdecoder API with its description and explaining its API.
                - Added new `index.md` for Sourcer API with its description and explaining its API.
                - Added ffhelper methods API references.
                - Added utils methods API references.
            - Added all API Parameters. 
                - Added new `params.md` for FFdecoder API explaining all its parameters.
                - Added new `params.md` for Sourcer API explaining all its parameters.
                - Added Mkdocs support with mkdocs.yml 
            - Implemented new `mkdocs.yml` with relevant parameters.
                - Added extended material theme with overridden parts.
                - Added site metadata with site_name, site_url, site_author, site_description, repo_name, repo_url, edit_uri, copyright etc.
                - Added navigation under sections for easily accessing each document.
                - Implemented Page tree for DeFFcode docs.
                - Added features like navigation.tracking, navigation.indexes, navigation.top, search.suggest, search.highlight, search.share, content.code.annotate.
                - Added separate palette [default]light(with primary:green accent: dark green) and [slate]dark(with primary:teal accent: light green) mode.
                - Added Color palette toggle switch with icon `material/home-lightning-bolt`.
                - Added support for all pymarkdown-extensions.
                - Added google fonts for text: `Quicksand` and code: `Fira Code`.
                - Added custom logo and icon for DeFFcode.
                - Added support for plugins like search, git-revision-date-localized, minify.
                - Added support for `mkdocstrings` plugin for auto-built API references.
                    * Added python handler for parsing python source-code to `mkdocstrings`.
                    * Improved source-code docs for compatibility with `mkdocstrings`.
                - Added support for extensions like `admonition`, `attr_list`, `codehilite`, `def_list`, `footnotes`, `meta`, and `toc`.
                - Added social icons and links.
                - Added custom `extra_css` and `extra_javascript`.
                - Added support for `en` (English) language.
            - Added new badges to README.md for displaying current status of CI jobs and coverage.
            - Added Roadmap to README.md
    - [x] CI:
        * **Automated CI support for different environments:**
            - Implemented auto-handling of dependencies installation, unit testing, and coverage report uploading.
            - Added GitHub Action workflow for Linux envs:
                - Added and configured `CIlinux.yml` to enable GitHub Action workflow for Linux-based Testing Envs.
                - Added `3.7+` python-versions to build matrix.
                - Added code coverage through `codecov/codecov-action@v2` workflow for measuring unit-tests effectiveness.
                    * Implemented behavior to about coverage upload on timeout(error code `124`) in pytests.
            - Added Appveyor workflow for Windows envs: 
                - Add and configured `appveyor.yml` to enable Appveyor workflow for Windows-based Testing Envs.
                - Added `3.7+` 64-bit python-versions to build matrix.
                - Enabled `fast_finish` to exit immediately on error.
            - Added Azure-Pipelines workflow for MacOS envs: 
                - Add and configured `azure-pipelines.yml` to enable Azure-Pipelines workflow for MacOS-based Testing Envs.
                - Added code coverage through `codecov` workflow for measuring unit-tests effectiveness.
                    * Added online auto validation of `codecov` bash script using `SH256SUM` and `sig` files as recommended.
                - Implemented behavior to about coverage upload on timeout(error code `124`) in pytests.
                - Added `3.7+` python-versions to build matrix.
            - Added automated flake8 testing to discover any anomalies in code.
            - Added `master` branches for triggering CI.
        * **Implement new automated Docs Building and Deployment on `gh-pages` through GitHub Actions workflow:**
            - Added new workflow yaml `docs_deployer.yml` for automated docs deployment.
            - Added different jobs with ubuntu-latest environement to build matrix.
            - Added `actions/checkout@v2` for repo checkout and `actions/setup-python@v2` for python environment.
            - Pinned python version to `3.8` for python environment in docs building.
            - Added `GIT_TOKEN`, `GIT_NAME`, `GIT_EMAIL` environment variables through secrets.
            - Added Mkdocs Material theme related python dependencies and environments.
            - Added push on `master` and `dev` branch `release` with `published` as triggers.
            - Pinned `mkdocstrings==0.17.0`.
        * **Added new Automated Docs Versioning:**
            - Implemented Docs versioning through `mike`.
            - Separate new workflow steps to handle different versions.
            - Added step to auto-create `RELEASE_NAME` environment variable from DeFFcode version file.
            - Update docs deploy workflow to support `latest`, `release` and `dev` builds.
            - Added automatic release version extraction from GitHub events.
        * **Added Skip Duplicate Actions Workflow to DeFFcode Docs Deployer:**
            - Added Skip Duplicate Actions(`fkirc/skip-duplicate-actions@master`) Workflow to DeFFcode Docs Deployer to prevent redundant duplicate workflow-runs.
    - [x] Maintenance: 
        * **New DeFFcode project issue and PR templates:**
            - Added PR template:
                - Added a pull request template(`PULL_REQUEST_TEMPLATE.md`) for project contributors to automatically see the template's contents in the pull request body.
                - Added Brief Description, Requirements / Checklist, Related Issue, Context, Types of changes blocks.
            - Added Proposal, Bug-Report and Question templates:
                - Created an `ISSUE_TEMPLATE` subdirectory to contain multiple issue templates.
                - Add manually-created Proposal(`proposal.md`) and Question(`question.md`) issue template for project contributors to automatically see the template's contents in the issue body.
                    - Added Brief Description, Acknowledgment, Context, Current Environment, Any Other Information like blocks.
                - Add an manually-created Bug Report(`bug_report.md`) issue template to `ISSUE_TEMPLATE` subdirectory for project contributors to automatically see the template's contents in the issue body.
                    - Added Brief Description, Acknowledgment, Context, Current Environment, Expected Behavior, Actual Behavior, Possible Fix, Steps to reproduce, Miscellaneous like blocks.
                - Added YAML frontmatter to each issue template to pre-fill the issue title, automatically add labels and assignees, and give the template a name and description.
                - Added a `config.yml` file to the `.github/ISSUE_TEMPLATE` folder to customize the issue template chooser that people see when creating a new issue.
                - Set `blank_issues_enabled` parameter to `false` to encourage contributors to use issue templates.
                - Added `contact_links` parameter with gitter community link to receive regular issues outside of GitHub.
            - Added new `FUNDING.yml` with ko-fi donation link.
            - Added `.gitattributes` for DeFFcode, that set the default behavior, in case people don't have `core.autocrlf` set.
            - Imported Codecov config(`codecov.yml`) from vidgear to modify coverage parameters.
    - [x] Tests:
        * **Added DeFFcode unit tests with `pytest`:**
            - Added `essential.py` for defining all essential functions necessary for DeFFcode unit tests.
            - Added `return_static_ffmpeg`, `remove_file_safe`, `return_testvideo_path`, return_generated_frames_path, `actual_frame_count_n_frame_size` essential functions.
            - Added `is_windows` global variable.
            - Added related imports and logging.
            - Added `__init__.py`.
            - Moved all files to `test` folder.
            - Added DeFFcode's utils unit tests with pytest. 
                - Added new `test_loggerhandler` and `test_dict2Args` tests.
            - Added DeFFcode's ffhelper unit tests with pytest. 
                - Added new `test_ffmpeg_binaries_download`, `test_validate_ffmpeg`, `test_get_valid_ffmpeg_path`, `test_check_sp_output`, `test_is_valid_url`, `test_is_valid_image_seq`, and `test_validate_imgseqdir` parametrize tests.
            - Added DeFFcode's Sourcer API unit tests with pytest. 
                - Added new `test_source` and `test_probe_stream_n_retrieve_metadata` parametrize tests.
            - Added DeFFcode's FFdecoder API unit tests with pytest. 
                - Added new `test_source_playback`, `test_frame_format`, `test_metadata`, `test_seek_n_save`,  and `test_FFdecoder_params` parametrize unit tests.
            - Added related imports and logging.
            - Added unit test for `delete_file_safe` utils function.
    - [x] Bash: 
        - 🔧 Imported prepare_dataset.sh from vidgear for downloading pytest datasets to `temp` dir.

??? success "Updates/Improvements" 
    - [x] FFdecoder API:
        - Removed redundant forcing `-r` FFmpeg parameter for image sequences as source.
        - Removed redundant checks on `-vf` FFmpeg parameter.
        - FFmpeg parameter `-s` will be discarded in favor of `-custom_resolution` attribute.
        - Replaced `-constant_framerate` with FFmpeg `-framerate` attribute.
        - Replaced `-custom_source_params` with correct `-custom_sourcer_params` attribute.
        - Renamed `operational_mode` metadata parameter to `ffdecoder_operational_mode`.
    - [x] Sourcer API:
        - Converted all Sourcer APIs public available variables into private ones for stability.
          * All Sourcer's publicly accessed variable metadata values in FFdecoder, therefore replaced with dictionary counterparts.
        - Moved FFmpeg path validation and handling to Sourcer from FFdecoder API.
          * Moved `-ffmpeg_download_path` dictionary attribute to Sourcer API's `sourcer_params` parameter.
          * Moved dependencies and related functions.
    - [x] CI:
        - Excluded `dev` branch from triggering workflow on any environment. 
            - Updated yaml files to exclude beta `dev` branch from  triggering workflow on any environment.
            - Restricted codecov  to use only `master` branch.
        - Re-implemented `fkirc/skip-duplicate-actions@master` to Skip individual deploy steps instead of Skip entire jobs
    - [x] Docs:
        - Updated PR.md 
            - Added instructions to download `prepare_dataset.sh` using curl.
            - Updated dependencies for `pytest`.
        - Updated advanced.md 
            - Updated generating Video from Image sequence to save video using OpenCV writer instead of WriteGear API.
              - Added `frame_format="bgr24"`and additional instructions regarding OpenCV writer.
              - Updated example codes with new changes.
            - Rearranged examples placement.
        - Updates to custom.css 
            - Added donation sponsor link in page footer with heart animation.
            - Added bouncing heart animation through pure CSS.
            - Added Bold property to currently highlighted link in Navigation Bar.
            - Updated Navigation Bar title font size.
            - Updated version list text to uppercase and bold.
            - Updated icon for task list unchecked.
            - Added more top-padding to docs heading.
            - Updated Block quote symbol and theming.
            - Updated Custom Button theming to match docs.
            - Added new custom classes to create shadow effect in dark mode for better visibility.
            - Updated dark mode theme "slate" hue to 285.
        - Updated admonitions colors.
        - Updated gitter sidecard UI colors and properties.
        - Reflected recent changes in Sourcer and FFdecoder API's metadata.
        - Updated sample code formatting from `sh` to `json`.
        - Added missing docs for `delete_file_safe` utils function.
        - Updated Download Test Datasets instructions.
        - Updated contribution guidelines and installation docs with related changes.
        - Updated License Notice.
        - Updated code comments.
        - Updated logging messages.
        - Updated Deffcode Logo and Tagline to be dark-mode friendly.
        - Adjusted asset alignment.
        - Updated example code.
        - Updated Installation instructions, Requirements and Roadmap.
        - Corrected links to documents.
        - Updated project description.
        - Updated LICENSE.
        - Updated indentation and code comments
        - Re-aligned text and images in README.md
        - Adjusted image classes and width.
    - [x] Maintenance: 
        - Updated LICENSE notice to add vidgear notice.
        - Bumped version to `0.2.0`
        - Added useful comments for convenience.

??? danger "Breaking Updates/Changes"
    - [x] :skull_crossbones: Sourcer API will now raises Assertion error if `probe_stream()` not called before calling `retrieve_metadata()`.
    - [x] :skull_crossbones: Only `-framerate` values greater than `0.0` are now valid.
    - [x] :skull_crossbones: Renamed `decode_stream` to `probe_stream` in Sourcer API.
    - [x] :skull_crossbones: Any of _video bitrate_ or _video framerate_ are sufficient to validate if source contains valid video stream(s).
    - [x] :skull_crossbones: Any of _audio bitrate_ or _audio samplerate_ are sufficient to validate if source contains valid audio stream(s).

??? bug "Bug-fixes"
    - [x] APIs:
        - Added missing `delete_file_safe` function in utils. 
            - Imported `delete_file_safe` from vidgear to safely deletes files at given path.
        - Fixed forward slash bugs in regex patterns.
        - Fixed IndexError when no bitrate was discovered in given source.
        - Fixed FFmpeg subprocess pipeline not terminating gracefully in FFdecoder API.
        - Fixed `__version__` not defined in DeFFcode's `__init__.py` that throws `AttributeError: module 'deffcode' has no attribute '__version__'` on query.
            - Added necessary import in `__init__.py`.
    - [x] Docs:
        - Fixed missing `"-vcodec": "h264_cuvid"` value in example code.
        - Fixed typos in filenames in utils.py
        - Fixed internal missing or invalid hyperlinks.
        - Fixed improper docs context and typos.
        - Fixed "year" in license notice.
        - Fixed content spacing.
        - Fixed Gitter Community Link in Mkdocs.
        - Fixed typos in README.md.
        - Fixed typos in license notices.
        - Fixed typos in code comments.
        - Fixed typos in example code.
    - [x] CI:
        - Fixed missing FFmpeg dependency bug in GitHub Actions.
        - Fixes typo in Docs Deployer yaml.
        - Fixed if condition skipping when need is skipping
    - [x] Maintenance: 
        - Added missing imports.
        - Fixed redundant conditional logics.
        - Removed or Replaced redundant conditions and definitions.
        - Fixed minor typos in templates.

??? question "Pull Requests"
    * PR #5
    * PR #6
    * PR #8
    * PR #9
    * PR #11
    * PR #12
    * PR #13
    * PR #14

&nbsp; 

&nbsp; 

## v0.1.0 (2022-03-07)

??? new "New Features"
    - [x] **:tada: Open-Sourced DeFFcode under the Apache 2.0 License.**
    - [x] **Added new Classes(APIs):**
        * FFdecoder: Performant Real-time **Video frames Generator** for generating blazingly fast video frames(RGB ndarray by default).
        * Sourcer: Extracts source video metadata _(bitrate, resolution, framerate, nframes etc.)_ using its subprocess FFmpeg output.
    - [x] **Added new Helper functions:**
        * ffhelper: Backend FFmpeg Wrapper that handles all subprocess transactions and gather data.
        * utils: Handles all additional Utilizes required for functioning of DeFFcode.
    - [x] **First PyPi Release:**
        * Released DeFFcode to Python Package Index (PyPI)
        * Added `setup.py` and related metadata.
        * Added `version.py`
    - [x] **Docs:** 
        * Added abstract and related information in README.md
        * Added installation instructions.
        * Added preliminary usage examples.
    - [x] **Maintenance:**
        * Added LICENSE.
        * Added `.gitignore`

??? success "Updates/Improvements"  
    - [x] Maintenance:
        * Bumped version to `0.1.0`
        * Updated LICENSE notice to add vidgear code usage notice.

??? danger "Breaking Updates/Changes"
    - [x] :skull_crossbones: **Fixed support for Python-3.7 and above legacies only.**

??? bug "Bug-fixes"
    - [x] Docs:
        * Fixed hyperlinks in README.
        * Fixed indentation and spacing.
        * Fixed typos and updated context.
        * Removed dead code.

&nbsp; 

&nbsp; 
