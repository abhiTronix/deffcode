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
import platform
import re
import subprocess as sp
from pathlib import Path
from typing import Any

# import utils packages
from .utils import logger_handler

# define logger
logger = logging.getLogger("FFhelper")
logger.propagate = False
logger.addHandler(logger_handler())
logger.setLevel(logging.DEBUG)

# set default timeout for subprocesses
MAX_TIMEOUT_SUBPROCESS: float = float(os.getenv("MAX_TIMEOUT_SUBPROCESS", 10.0))
# set grace period (seconds) between SIGTERM and SIGKILL when terminating
# a timed-out subprocess. Allows FFmpeg to flush buffers and release hardware
# resources before being force-killed.
TERMINATE_TIMEOUT_SUBPROCESS: float = float(os.getenv("TERMINATE_TIMEOUT_SUBPROCESS", 2.0))


def get_valid_ffmpeg_path(
    custom_ffmpeg: str = "",
    is_windows: bool = False,
    verbose: bool = False,
) -> str | bool:
    """
    ## get_valid_ffmpeg_path

    Validate the given FFmpeg path/binaries, and returns a valid FFmpeg executable path.

    Parameters:
        custom_ffmpeg (string): path to custom FFmpeg executables
        is_windows (boolean): is running on Windows OS?
        verbose (bool): enables verbose for its operations

    **Returns:** A valid FFmpeg executable path string.
    """
    final_path = ""
    if custom_ffmpeg:
        # if custom FFmpeg path is given assign to local variable
        ffmpeg_exe = "ffmpeg.exe" if is_windows else "ffmpeg"
        if os.path.isfile(custom_ffmpeg):
            # check if valid FFmpeg file exist
            final_path += custom_ffmpeg
        elif os.path.isfile(os.path.join(custom_ffmpeg, ffmpeg_exe)):
            # check if FFmpeg directory exists, if does, then check for valid file
            final_path = os.path.join(custom_ffmpeg, ffmpeg_exe)
        else:
            # else return False
            verbose and logger.debug("No valid FFmpeg executables found at Custom FFmpeg path!")
            return False
    else:
        # otherwise assign ffmpeg binaries from system `PATH` (on every OS)
        final_path += "ffmpeg"

    verbose and logger.debug("Final FFmpeg Path: {}".format(final_path))

    # Final Auto-Validation for FFmeg Binaries. returns final path if test is passed
    return final_path if validate_ffmpeg(final_path, verbose=verbose) else False


def validate_ffmpeg(path: str, verbose: bool = False) -> bool:
    """
    ## validate_ffmpeg

    Validate FFmpeg Binaries. Returns `True` if validity test passes successfully.

    Parameters:
        path (string): absolute path of FFmpeg binaries
        verbose (bool): enables verbose for its operations

    **Returns:** A boolean value, confirming whether tests passed, or not?.
    """
    try:
        # get the FFmpeg version
        version = check_sp_output([path, "-version"])
        firstline = version.split(b"\n")[0]
        version = firstline.split(b" ")[2].strip()
        if verbose:  # log if test are passed
            logger.debug("FFmpeg validity Test Passed!")
            logger.debug(
                "Found valid FFmpeg Version: `{}` installed on this system".format(version)
            )
    except Exception as e:
        # log if test are failed
        if verbose:
            logger.exception(str(e))
            logger.warning("FFmpeg validity Test Failed!")
        return False
    return True


def get_supported_pixfmts(path: str) -> list[tuple[str, str, str]]:
    """
    ## get_supported_pixfmts

    Find and returns all FFmpeg's supported pixel formats.

    Parameters:
        path (string): absolute path of FFmpeg binaries

    **Returns:** List of supported pixel formats as (PIXEL FORMAT, NB_COMPONENTS, BITS_PER_PIXEL).
    """
    pxfmts = check_sp_output([path, "-hide_banner", "-pix_fmts"])
    splitted = pxfmts.split(b"\n")
    srtindex = [i for i, s in enumerate(splitted) if b"-----" in s]
    # extract video encoders
    supported_pxfmts = [
        x.decode("utf-8").strip() for x in splitted[srtindex[0] + 1 :] if x.decode("utf-8").strip()
    ]
    # compile regex
    finder = re.compile(r"([A-Z]*[\.]+[A-Z]*\s[a-z0-9_-]*)(\s+[0-4])(\s+[0-9]+)")
    # find all outputs
    outputs = finder.findall("\n".join(supported_pxfmts))
    # return output findings
    return [(list(o[0].split(" "))[-1], o[1].strip(), o[2].strip()) for o in outputs if len(o) == 3]


def get_supported_vdecoders(path: str) -> list[str]:
    """
    ## get_supported_vdecoders

    Find and returns all FFmpeg's supported video decoders.

    Parameters:
        path (string): absolute path of FFmpeg binaries

    **Returns:** List of supported decoders.
    """
    decoders = check_sp_output([path, "-hide_banner", "-decoders"])
    splitted = decoders.split(b"\n")
    # extract video encoders
    supported_vdecoders = [
        x.decode("utf-8").strip()
        for x in splitted[2 : len(splitted) - 1]
        if x.decode("utf-8").strip().startswith("V")
    ]
    # compile regex
    finder = re.compile(r"[A-Z]*[\.]+[A-Z]*\s[a-z0-9_-]*")
    # find all outputs
    outputs = finder.findall("\n".join(supported_vdecoders))
    # return output findings
    return [list(o.split(" "))[-1] for o in outputs]


def get_supported_demuxers(path: str) -> list[str]:
    """
    ## get_supported_demuxers

    Find and returns all FFmpeg's supported demuxers.

    Parameters:
        path (string): absolute path of FFmpeg binaries

    **Returns:** List of supported demuxers.
    """
    # extract and clean FFmpeg output
    demuxers = check_sp_output([path, "-hide_banner", "-demuxers"])
    splitted = [x.decode("utf-8").strip() for x in demuxers.split(b"\n")]
    split_index = next((idx for idx, s in enumerate(splitted) if "--" in s), None)
    if split_index is None:
        logger.warning(
            "Failed to locate demuxer separator `--` in FFmpeg `-demuxers` output. "
            "Returning empty list of supported demuxers."
        )
        return []
    supported_demuxers = splitted[split_index + 1 : len(splitted) - 1]
    # search all demuxers
    outputs = [re.search(r"\s[a-z0-9_,-]{2,}\s", d) for d in supported_demuxers]
    outputs = [o.group(0) for o in outputs if o]
    # return demuxers output
    return [o.strip() if "," not in o else o.split(",")[-1].strip() for o in outputs]


def extract_device_n_demuxer(
    path: str, machine_OS: str | None = None, verbose: bool = False
) -> tuple[list[Any], str]:
    """
    ## get_valid_devicepath

    Discovers and extracts all Video-Capture device(s) name/path/index present on system and
    supported by valid OS specific FFmpeg demuxer.

    Parameters:
        path (string): absolute path of FFmpeg binaries.
        machine_OS(string): OS running _(Must be a value of `platform.system()` module)_.
        verbose (bool): enables/disables verbose.

    **Returns:** Tuple of list of supported device(s) path/name/index and OS specific demuxer used.
    """
    # validate `machine_OS` parameter value
    assert machine_OS is not None and isinstance(machine_OS, str), (
        "`machine_OS` parameter value is empty or invalid type. Aborting!"
    )

    # initialize params
    devices: list[Any] = []  # handles devices discovered
    req_demuxer: str | None = None  # handle required demuxer
    hint = ""  # handles likely reason if no devices discovered

    # define all valid FFmpeg demuxers w.r.t OS platforms
    valid_demuxers = {"Windows": "dshow", "Darwin": "avfoundation", "Linux": "v4l2"}

    # check OS is supported
    if machine_OS.strip() not in list(valid_demuxers.keys()):
        # raise error if OS isn't supported
        raise ValueError(
            """Unsupported OS detected! The `source_demuxer='auto'` value isn't supported on your OS,
                Kindly assign `source` and `source_demuxer` parameter values manually."""
        )
    else:
        # assign required demuxer
        req_demuxer = valid_demuxers[machine_OS.strip()]

    # log if specified
    verbose and logger.debug("Auto-Searching for valid devices...")

    # assert if demuxer is supported by provided ffmpeg.
    assert req_demuxer in get_supported_demuxers(path), (
        "Required `{}` demuxer isn't supported by provided FFmpeg binaries. Kindly compile FFmpeg with \
            suitable flags or manually assign `source` and `source_demuxer` parameter values. Aborting!".format(
            valid_demuxers[machine_OS]
        )
    )
    # create default ffmpeg command (for Windows and MacOS)
    default_ffcommand = "-hide_banner -list_devices true -f {} -i dummy".format(req_demuxer)

    # find all OS specific FFmpeg devices path and demuxer
    if machine_OS == "Windows":
        # get metadata
        metadata = check_sp_output(
            [path, *default_ffcommand.split(" ")],
            force_retrieve_stderr=True,
            timeout=MAX_TIMEOUT_SUBPROCESS,
        )
        # clean and split metadata
        splitted = [x.decode("utf-8").strip() for x in metadata.split(b"\n")]
        # find video only
        head, _sep, _tail = "\n".join(splitted).partition("DirectShow audio")
        if head.strip():
            # compile regex
            finder = re.compile(r'"(.*?[^\\])"')
            # find all outputs
            outputs = finder.findall(head.strip())
            # return output findings
            devices = [o.strip() for o in outputs if not (o.startswith("@device"))]
    elif machine_OS == "Linux":
        # get devices if `video4linux` drivers are correctly configured.
        metadata = b""
        try:
            metadata = check_sp_output(
                ["v4l2-ctl", "--list-devices"],
                force_retrieve_stderr=True,
            )
            # blame permissions only if some device exists but isn't accessible
            # (dangling symlinks don't count as devices)
            if any(
                os.path.exists(x) and not os.access(x, os.R_OK | os.W_OK)
                for x in Path("/dev").glob("video*")
            ):
                hint = (
                    " Permission denied! Add your username to the `video` group to fix this error."
                )
        except FileNotFoundError:
            hint = " Kindly install `v4l-utils` package on your linux machine."
        # decode metadata
        decoded = metadata.decode("utf-8").strip()
        # clean metadata
        clean_n_splitted = [
            x.strip() for x in decoded.split("\n\n") if "/dev/video" in x and "):" in x
        ]
        # compile regex
        finder = re.compile(r"^[a-zA-Z0-9_.\- ]*")
        # iterate over data
        for data in clean_n_splitted:
            # find all valid device names
            device_name = [dev.strip() for dev in finder.findall(data) if dev]
            dev_paths = [x.strip() for x in data.split("\n") if "/dev/video" in x]
            # patch for multiple /dev/video paths for single device
            if len(dev_paths) > 1:
                # warn users about this
                verbose and logger.warning(
                    "Multiple `/dev/video` paths detected for {} device. This might take a while!".format(
                        device_name
                    )
                )
                # iterate over each device's paths
                for path in dev_paths:
                    # search in path properties
                    metadata_path = check_sp_output(
                        ["v4l2-ctl", "--device={}".format(path), "--all"],
                        timeout=MAX_TIMEOUT_SUBPROCESS,
                    )
                    # decode path metadata
                    decoded_path = metadata_path.decode("utf-8").strip()
                    if "Width/Height" in decoded_path and "Pixel Format" in decoded_path:
                        # append once required Width/Height and Pixel Format detected
                        devices.append({path: device_name})
                    else:
                        # skip path otherwise
                        pass
            elif len(dev_paths) == 1:
                # append path directly if only one
                devices.append({dev_paths[0]: device_name})
            else:
                pass
    else:  # Darwin OSes
        # get metadata
        metadata = check_sp_output(
            [path, *default_ffcommand.split(" ")],
            force_retrieve_stderr=True,
            timeout=MAX_TIMEOUT_SUBPROCESS,
        )
        # clean and split metadata
        splitted = [x.decode("utf-8").strip() for x in metadata.split(b"\n")]
        # find video only
        head, _sep, _tail = "\n".join(splitted).partition("AVFoundation audio")
        if head.strip():
            # compile regex
            finder = re.compile(r"\[[0-9]\](.*)")
            # find all outputs
            outputs = finder.findall(head)
            # return output findings
            devices = [o.strip() for o in outputs]

    # check if any devices were found
    if devices:
        # log everything if `verbose=True`
        if verbose:
            for idx, dev in enumerate(devices):
                logger.info(
                    "[{}]: {}".format(
                        idx,
                        (
                            dev
                            if machine_OS != "Linux"
                            else "{} at path `{}`".format(
                                next(iter(dev.values()))[0], next(iter(dev.keys()))
                            )
                        ),
                    )
                )
            logger.debug(
                "Auto-Search completed successfully! Found `{}` valid device(s).".format(
                    len(devices)
                )
            )
        # return list of device name/path/index and related demuxer
        return (devices, req_demuxer)
    else:
        # otherwise raise error
        raise RuntimeError(
            "API unable to discover any valid device(s) connected your machine. Aborting!" + hint
        )


def validate_imgseqdir(source: str, extension: str = "jpg", verbose: bool = False) -> bool:
    """
    ## validate_imgseqdir

    Validates Image Sequence by counting number of Image files.

    Parameters:
        source (string): video source to be validated
        extension (string): extension of image sequence.

    **Returns:** A boolean value, confirming whether tests passed, or not?.
    """
    # check if path exists
    dirpath = Path(source).parent
    try:
        if not (dirpath.exists() and dirpath.is_dir()):
            verbose and logger.warning(
                "Specified path `{}` doesn't exists or valid.".format(dirpath)
            )
            return False
        else:
            return len(list(dirpath.glob("*.{}".format(extension)))) > 2
    except:
        return False


def is_valid_image_seq(path: str, source: str | None = None, verbose: bool = False) -> bool:
    """
    ## is_valid_image_seq

    Checks Image sequence validity by testing its extension against
    FFmpeg's supported pipe formats and number of Image files.

    Parameters:
        path (string): absolute path of FFmpeg binaries
        source (string): video source to be validated
        verbose (bool): enables verbose for its operations

    **Returns:** A boolean value, confirming whether tests passed, or not?.
    """
    if source is None or not (source):
        logger.error("Source is empty!")
        return False
    # extract all FFmpeg supported protocols
    formats = check_sp_output([path, "-hide_banner", "-formats"])
    extract_formats = re.findall(r"\w+_pipe", formats.decode("utf-8").strip())
    supported_image_formats = [x.split("_")[0] for x in extract_formats if x.endswith("_pipe")]
    _filename, extension = os.path.splitext(source)
    # Test and return result whether scheme is supported
    if extension and source.endswith(tuple(supported_image_formats)):
        if validate_imgseqdir(source, extension=extension[1:], verbose=verbose):
            verbose and logger.debug(
                "A valid Image Sequence source of format `{}` found.".format(extension)
            )
            return True
        else:
            ValueError(
                "Given Image Sequence source of format `{}` contains insignificant(invalid) sample size, Check the `source` parameter value again!".format(
                    source.split(".")[1]
                )
            )
    else:
        verbose and logger.warning("Source isn't a valid Image Sequence")
        return False


def is_valid_url(path: str, url: str | None = None, verbose: bool = False) -> bool:
    """
    ## is_valid_url

    Checks URL validity by testing its scheme against
    FFmpeg's supported protocols.

    Parameters:
        path (string): absolute path of FFmpeg binaries
        url (string): URL to be validated
        verbose (bool): enables verbose for its operations

    **Returns:** A boolean value, confirming whether tests passed, or not?.
    """
    if url is None or not (url):
        logger.warning("URL is empty!")
        return False
    # extract URL scheme
    extracted_scheme_url = url.split("://", 1)[0]
    # extract all FFmpeg supported protocols
    protocols = check_sp_output([path, "-hide_banner", "-protocols"])
    splitted = [x.decode("utf-8").strip() for x in protocols.split(b"\n")]
    supported_protocols = splitted[splitted.index("Output:") + 1 : len(splitted) - 1]
    # RTSP is a demuxer somehow
    # support both RTSP and RTSPS(over SSL)
    supported_protocols += ["rtsp", "rtsps"] if "rtsp" in get_supported_demuxers(path) else []
    # Test and return result whether scheme is supported
    if extracted_scheme_url and extracted_scheme_url in supported_protocols:
        verbose and logger.debug(
            "URL scheme `{}` is supported by FFmpeg.".format(extracted_scheme_url)
        )
        return True
    else:
        verbose and logger.warning(
            "URL scheme `{}` isn't supported by FFmpeg!".format(extracted_scheme_url)
        )
        return False


def _stop_process_tree(pid: int, created_after: int = 0) -> None:
    """
    Internal (Windows only): force-stops a process and all its child processes. Calls Windows API
    directly, as spawning `taskkill` takes ~0.5s.

    Parameters:
        pid (int): process ID
        created_after (int): skips process created before this time _(Windows FILETIME)_, since
            an unrelated process can have a parent ID that Windows has reused
    """
    import ctypes
    from ctypes import byref, wintypes

    class ProcessEntry(ctypes.Structure):  # `PROCESSENTRY32W`
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", wintypes.LONG),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.WCHAR * wintypes.MAX_PATH),
        ]

    # own instance, so that `ctypes.windll` shared with other libraries stays untouched
    kernel32 = ctypes.WinDLL("kernel32")
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE

    # list running processes before stopping any, as stopping a launcher can end its child
    # too, which then no longer leads to the real FFmpeg
    parents = {}
    snapshot = wintypes.HANDLE(kernel32.CreateToolhelp32Snapshot(0x2, 0))  # TH32CS_SNAPPROCESS
    entry = ProcessEntry(dwSize=ctypes.sizeof(ProcessEntry))
    found = kernel32.Process32FirstW(snapshot, byref(entry))
    while found:
        parents[entry.th32ProcessID] = entry.th32ParentProcessID
        found = kernel32.Process32NextW(snapshot, byref(entry))
    kernel32.CloseHandle(snapshot)

    handles = []
    tree = [(pid, created_after)]
    for pid, created_after in tree:  # grows with child processes
        # PROCESS_TERMINATE | PROCESS_QUERY_LIMITED_INFORMATION
        handle = wintypes.HANDLE(kernel32.OpenProcess(0x0001 | 0x1000, False, wintypes.DWORD(pid)))
        if not handle:
            continue
        created, *others = (ctypes.c_ulonglong() for _ in range(4))
        kernel32.GetProcessTimes(handle, byref(created), *map(byref, others))
        if created.value < created_after:
            kernel32.CloseHandle(handle)
            continue
        handles.append(handle)
        tree += [(child, created.value) for child, parent in parents.items() if parent == pid]
    for handle in handles:
        kernel32.TerminateProcess(handle, 1)
        kernel32.CloseHandle(handle)


def kill_process(process: sp.Popen, graceful: bool = False) -> None:
    """
    ## kill_process

    Stops a running subprocess, without waiting for it to exit. On Windows, its whole
    process tree is force-stopped, since FFmpeg installed by a package manager (e.g.
    Chocolatey) can be a launcher shim running the real FFmpeg as its child process.

    Parameters:
        process (subprocess.Popen): process to be stopped
        graceful (bool): sends `SIGTERM` instead of `SIGKILL` _(no difference on Windows)_
    """
    if process.poll() is not None:
        return
    if os.name == "nt":
        _stop_process_tree(process.pid)
    else:
        process.terminate() if graceful else process.kill()


def check_sp_output(*args: Any, **kwargs: Any) -> bytes:
    """
    ## check_sp_output

    Executes a subprocess command and returns its `stdout` (or `stderr` when
    requested). On timeout, performs a two-step graceful shutdown — sends
    `SIGTERM` first to allow FFmpeg to flush buffers and release hardware
    resources (decoders, capture devices), then escalates to `SIGKILL` if the
    process fails to exit within a short grace period. On Windows, the whole
    process tree is force-stopped instead.

    Parameters:
        args (based on input): Non Keyword Arguments
        kwargs (based on input): Keyword Arguments
            force_retrieve_stderr (bool): If True, returns stderr. Also
                suppresses `CalledProcessError` on non-zero exit, since some
                FFmpeg diagnostic commands (e.g. `-list_devices`) emit useful
                output on stderr while exiting non-zero by design.
            timeout (float): Seconds to wait before terminating the process.

    **Returns:** A bytes value.
    """
    # workaround for python bug: https://bugs.python.org/issue37380
    if platform.system() == "Windows":
        # see comment https://bugs.python.org/msg370334
        sp._cleanup = lambda: None
        # without a console (e.g. `pythonw`), each command would open its own console window.
        # Otherwise share the console, so that Ctrl+C still stops the command
        import ctypes

        if not ctypes.WinDLL("kernel32").GetConsoleCP():
            kwargs.setdefault("creationflags", sp.CREATE_NO_WINDOW)

    # handle additional params
    retrieve_stderr = kwargs.pop("force_retrieve_stderr", False)
    timeout = kwargs.pop("timeout", None)
    # never inherit parent's stdin, avoids blocking on unexpected input reads
    kwargs.setdefault("stdin", sp.DEVNULL)

    # execute command in subprocess
    process = sp.Popen(
        *args,
        stdout=sp.PIPE,
        stderr=sp.PIPE if retrieve_stderr else sp.DEVNULL,
        **kwargs,
    )

    # communicate and poll process with two-step timeout handling
    timeout_occurred = False
    try:
        output, stderr = process.communicate(timeout=timeout)
    except sp.TimeoutExpired:
        timeout_occurred = True
        logger.warning(
            f"[Pipeline-Warning] :: Process exceeded timeout of {timeout}s. "
            "Attempting graceful termination..."
        )
        # Step 1: polite SIGTERM, give process a chance to clean up
        kill_process(process, graceful=True)
        try:
            output, stderr = process.communicate(timeout=TERMINATE_TIMEOUT_SUBPROCESS)
        except sp.TimeoutExpired:
            # Step 2: process ignored SIGTERM, force kill
            logger.error("[Pipeline-Error] :: Process unresponsive to SIGTERM. Hard killing...")
            kill_process(process)
            try:
                output, stderr = process.communicate(timeout=TERMINATE_TIMEOUT_SUBPROCESS)
            except sp.TimeoutExpired as e:
                # an orphaned child process still holds the pipes, so return what was read
                output, stderr = e.output or b"", e.stderr

    retcode = process.poll()

    # handle return code
    # Bypass CalledProcessError if caller wants stderr (some FFmpeg commands
    # exit non-zero by design) or if we killed the process via our timeout.
    if retcode and not retrieve_stderr and not timeout_occurred:
        logger.error(
            "[Pipeline-Error] :: {}".format(output.decode("utf-8") if output else "No output")
        )
        cmd = kwargs.get("args")
        if cmd is None:
            cmd = args[0]
        error = sp.CalledProcessError(retcode, cmd)
        error.output = output
        raise error

    # warn if process emitted nothing on either stream
    if not (bool(output) or bool(stderr)):
        logger.error(
            "[Pipeline-Error] :: Pipeline failed to extract any data from command: {}!".format(
                args[0] if args else []
            )
        )

    # return stderr when explicitly requested (and present), else stdout
    return stderr if retrieve_stderr and stderr else output
