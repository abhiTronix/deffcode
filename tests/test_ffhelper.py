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
import sys
import tempfile
import time

import pytest

from deffcode import ffhelper
from deffcode.ffhelper import (
    check_sp_output,
    extract_device_n_demuxer,
    get_supported_demuxers,
    get_valid_ffmpeg_path,
    is_valid_image_seq,
    is_valid_url,
    kill_process,
    validate_ffmpeg,
    validate_imgseqdir,
)
from deffcode.utils import logger_handler

from .essentials import (
    is_windows,
    return_generated_frames_path,
    return_static_ffmpeg,
    return_testvideo_path,
)

# define test logger
logger = logging.getLogger("Test_ffhelper")
logger.propagate = False
logger.addHandler(logger_handler())
logger.setLevel(logging.DEBUG)


@pytest.mark.parametrize("paths", ["wrong_test_path", return_static_ffmpeg()])
def test_validate_ffmpeg(paths: str) -> None:
    """
    Testing FFmpeg Static binaries validation
    """
    try:
        output = validate_ffmpeg(paths, verbose=True)
        if paths != "wrong_test_path":
            assert bool(output), "Validation Test failed at path: {}".format(paths)
    except Exception as e:
        if paths == "wrong_test_path":
            pass
        else:
            pytest.fail(str(e))


@pytest.mark.parametrize(
    "paths, results",
    [
        ("", True),  # system `PATH` (on every OS)
        ("wrong_test_path", False),
        (return_static_ffmpeg(), True),
        (os.path.dirname(return_static_ffmpeg()), True),
    ],
)
def test_get_valid_ffmpeg_path(paths: str, results: bool) -> None:
    """
    Testing FFmpeg excutables validation and correction, without any auto-download.
    """
    output = get_valid_ffmpeg_path(custom_ffmpeg=paths, is_windows=is_windows, verbose=True)
    assert bool(output) == results, "FFmpeg excutables validation Test failed at path: {}".format(
        paths
    )


@pytest.mark.xfail(raises=Exception)
def test_check_sp_output() -> None:
    """
    Testing check_sp_output method raises CalledProcessError on invalid flags.
    """
    check_sp_output(["ffmpeg", "-Vv"], timeout=2.0)


def test_check_sp_output_happy_path() -> None:
    """
    Testing check_sp_output returns stdout bytes for a successful command.
    """
    output = check_sp_output([return_static_ffmpeg(), "-version"], timeout=5.0)
    assert isinstance(output, bytes) and len(output) > 0, "Expected non-empty stdout"
    assert b"ffmpeg version" in output, "Expected ffmpeg version banner in stdout"


def test_check_sp_output_stdin_devnull(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Testing check_sp_output defaults `stdin` to DEVNULL, while honoring caller override.
    """
    seen = []
    real_popen = ffhelper.sp.Popen

    def spy(*args, **kwargs):
        seen.append(kwargs.get("stdin"))
        return real_popen(*args, **kwargs)

    monkeypatch.setattr(ffhelper.sp, "Popen", spy)
    check_sp_output([return_static_ffmpeg(), "-version"], timeout=5.0)
    check_sp_output([return_static_ffmpeg(), "-version"], stdin=None, timeout=5.0)
    assert seen == [ffhelper.sp.DEVNULL, None], f"Unexpected stdin values: {seen}"


@pytest.mark.skipif(not is_windows, reason="console windows are Windows-only")
@pytest.mark.parametrize("parent, shared", [("pythonw.exe", False), ("python.exe", True)])
def test_check_sp_output_console(parent: str, shared: bool) -> None:
    """
    Testing check_sp_output opens no console window in apps without a console (#113), and
    otherwise shares the app's console, so that Ctrl+C still stops the command.
    """
    # prints its console window handle, and whether parent is attached to the same console
    code = (
        "import ctypes, sys; k = ctypes.windll.kernel32; pids = (ctypes.c_ulong * 64)();"
        "k.GetConsoleProcessList(pids, 64); print(k.GetConsoleWindow(), int(sys.argv[1]) in pids)"
    )
    command = [sys.executable, "-c", code]
    app = (
        "import os, sys; from deffcode.ffhelper import check_sp_output;"
        "print(check_sp_output([*sys.argv[1:], str(os.getpid())], timeout=10).decode())"
    )
    output = subprocess.check_output(
        [os.path.join(os.path.dirname(sys.executable), parent), "-c", app, *command],
        creationflags=subprocess.CREATE_NO_WINDOW,  # gives `python.exe` a console without window
        timeout=30,
    )
    assert output.split() == [b"0", str(shared).encode()], f"Unexpected console: {output}"


def test_check_sp_output_force_retrieve_stderr_bypass() -> None:
    """
    Testing that `force_retrieve_stderr=True` suppresses CalledProcessError on
    non-zero exit and returns stderr bytes. Mirrors how `extract_device_n_demuxer`
    consumes `ffmpeg -list_devices` output (which exits non-zero by design).
    """
    # `-list_devices true -i dummy` exits non-zero on every platform
    cmd = [
        return_static_ffmpeg(),
        "-hide_banner",
        "-list_devices",
        "-i",
        "dummy",
    ]
    stderr = check_sp_output(cmd, force_retrieve_stderr=True, timeout=5.0)
    assert isinstance(stderr, bytes), "Expected bytes return on stderr bypass"


def test_check_sp_output_graceful_timeout() -> None:
    """
    Testing two-step timeout handling: a long-running FFmpeg process must be
    terminated within roughly `timeout + grace_period` seconds and must NOT
    raise CalledProcessError (timeout kills are bypassed by design).
    """
    # null source → null sink loop runs forever; ensures we hit the timeout
    cmd = [
        return_static_ffmpeg(),
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "lavfi",
        "-i",
        "nullsrc",
        "-t",
        "60",
        "-f",
        "null",
        "-",
    ]
    timeout = 1.0
    start = time.monotonic()
    output = check_sp_output(cmd, timeout=timeout)
    elapsed = time.monotonic() - start
    # must return bytes (possibly empty), no exception
    assert isinstance(output, bytes), "Expected bytes return on graceful timeout"
    # must complete within timeout + 2s grace + reasonable overhead
    assert elapsed < timeout + 5.0, f"Process took {elapsed:.2f}s — graceful shutdown likely stuck"


def _shim_cmd(duration: int) -> list[str]:
    """
    Returns a realtime FFmpeg command launched through a parent process, like the
    launcher shims of package managers (e.g. Chocolatey) do.
    """
    shim = "import subprocess, sys; sys.exit(subprocess.call(sys.argv[1:]))"
    ffmpeg_cmd = ["-re", "-f", "lavfi", "-i", "testsrc=size=64x64", "-f", "rawvideo", "-t"]
    return [sys.executable, "-c", shim, return_static_ffmpeg(), *ffmpeg_cmd, str(duration), "-"]


@pytest.mark.skipif(not is_windows, reason="process tree is only stopped on Windows")
@pytest.mark.parametrize("graceful", [True, False])
def test_kill_process_tree(graceful: bool) -> None:
    """
    Testing kill_process stops the real FFmpeg too, when launched through a shim (#101).
    """
    process = subprocess.Popen(_shim_cmd(60), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
    # wait until real FFmpeg is running
    assert process.stdout.read(1), "Test failed - FFmpeg never started"
    kill_process(process, graceful=graceful)
    # `stdout` only reaches EOF once real FFmpeg is gone
    process.communicate(timeout=10)
    # must be a no-op on an exited process
    kill_process(process)


@pytest.mark.skipif(not is_windows, reason="Windows only")
def test_stop_process_tree_reused_pid() -> None:
    """
    Testing a process older than its supposed parent (reused parent ID) is never stopped.
    """
    process = subprocess.Popen(_shim_cmd(60), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
    try:
        ffhelper._stop_process_tree(process.pid, created_after=2**63)
        with pytest.raises(subprocess.TimeoutExpired):
            process.wait(timeout=1)
    finally:
        kill_process(process)
        process.communicate(timeout=10)


def test_check_sp_output_shim_timeout() -> None:
    """
    Testing `timeout` bounds the call, even if real FFmpeg outlives its launcher shim (#101).
    """
    start = time.monotonic()
    output = check_sp_output(_shim_cmd(20), timeout=1.0)
    elapsed = time.monotonic() - start
    assert isinstance(output, bytes), "Expected bytes return on timeout"
    assert elapsed < 12.0, f"Process took {elapsed:.2f}s - timeout not honored"


@pytest.mark.parametrize(
    "URL, result",
    [
        ("rtmp://live.twitch.tv/", True),
        (None, False),
        ("unknown://invalid.com/", False),
    ],
)
def test_is_valid_url(URL: str | None, result: bool) -> None:
    """
    Testing is_valid_url method
    """
    try:
        result_url = is_valid_url(return_static_ffmpeg(), url=URL, verbose=True)
        assert result_url == result, "URL validity test Failed!"
    except Exception as e:
        pytest.fail(str(e))


@pytest.mark.parametrize(
    "source, result",
    [
        (return_generated_frames_path(return_static_ffmpeg()), True),
        (None, False),
        (return_testvideo_path(), False),
        (
            "{}/Downloads/Test_videos/{}".format(tempfile.gettempdir(), "invalid.png"),
            False,
        ),
    ],
)
def test_is_valid_image_seq(source: str | None, result: bool) -> None:
    """
    Testing test_is_valid_image_seq method
    """
    try:
        result_url = is_valid_image_seq(return_static_ffmpeg(), source=source, verbose=True)
        assert result_url == result, "Image sequence validity test Failed!"
    except Exception as e:
        result and pytest.fail(str(e))


@pytest.mark.parametrize(
    "path, result",
    [
        (return_generated_frames_path(return_static_ffmpeg()), True),
        ("unknown://invalid.com/", False),
    ],
)
def test_validate_imgseqdir(path: str, result: bool) -> None:
    """
    Testing validate_imgseqdir method
    """
    try:
        output = validate_imgseqdir(path, extension="png", verbose=True)
        assert output == result, "Image sequence directory validity test Failed!"
    except Exception as e:
        result and pytest.fail(str(e))


@pytest.mark.xfail(raises=ValueError)
def test_extract_device_n_demuxer() -> None:
    """
    Testing extract_device_n_demuxer method
    """
    extract_device_n_demuxer(return_static_ffmpeg(), machine_OS="invalid", verbose=True)


@pytest.mark.parametrize(
    "installed, nodes, accessible, hint",
    [
        (False, [], True, "v4l-utils"),  # `v4l2-ctl` not installed (#106)
        (True, [], False, None),  # no camera (#103)
        (True, ["/dev/missing"], False, None),  # dangling symlink, still no camera
        (True, [__file__], False, "`video` group"),  # any existing path stands in for a device
        (True, [__file__], True, None),
    ],
)
def test_linux_device_discovery_failure(
    monkeypatch: pytest.MonkeyPatch,
    installed: bool,
    nodes: list[str],
    accessible: bool,
    hint: str | None,
) -> None:
    """
    Testing failed device discovery on Linux always raises RuntimeError, with the right hint
    """

    def v4l2_ctl(*args, **kwargs) -> bytes:
        if not installed:
            raise FileNotFoundError("v4l2-ctl")
        return b"Cannot open device /dev/video0, exiting.\n"

    logs: list[str] = []
    monkeypatch.setattr(ffhelper.logger, "error", logs.append)
    monkeypatch.setattr(ffhelper, "get_supported_demuxers", lambda _: ["v4l2"])
    monkeypatch.setattr(ffhelper, "check_sp_output", v4l2_ctl)
    monkeypatch.setattr(ffhelper.Path, "glob", lambda *_: iter(nodes))
    monkeypatch.setattr(ffhelper.os, "access", lambda *_: accessible)
    with pytest.raises(RuntimeError, match="unable to discover any valid device") as error:
        extract_device_n_demuxer("ffmpeg", machine_OS="Linux")
    assert [h for h in ("v4l-utils", "`video` group") if h in str(error.value)] == (
        [hint] if hint else []
    )
    assert not logs


def test_get_supported_demuxers_valid() -> None:
    """
    Testing get_supported_demuxers returns a non-empty list when the FFmpeg
    `-demuxers` output contains the expected `--` separator.
    """
    demuxers = get_supported_demuxers(return_static_ffmpeg())
    assert isinstance(demuxers, list) and len(demuxers) > 0, (
        "Expected a non-empty list of supported demuxers from a valid FFmpeg binary."
    )


def test_get_supported_demuxers_missing_separator(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Testing get_supported_demuxers safely returns an empty list (instead of
    raising StopIteration) when the FFmpeg `-demuxers` output is missing
    the `--` separator.
    """
    # simulate malformed FFmpeg output with no `--` separator line
    malformed_output = b"File formats:\n D. = Demuxing supported\n garbage line\n"
    monkeypatch.setattr(ffhelper, "check_sp_output", lambda *args, **kwargs: malformed_output)
    result = get_supported_demuxers("fake_ffmpeg")
    assert result == [], "Expected empty list when `--` separator is missing from demuxers output."
