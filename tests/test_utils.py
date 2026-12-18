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

import io
import logging
import os
import subprocess
import sys
import tempfile
from os.path import expanduser
from typing import Any

import pytest

from deffcode.utils import delete_file_safe, dict2Args, logger_handler, strip_url_credentials

from .essentials import return_static_ffmpeg

# define test logger
logger = logging.getLogger("Test_Utilities")
logger.propagate = False
logger.addHandler(logger_handler())
logger.setLevel(logging.DEBUG)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("-i http://bob:s3cret@127.0.0.1:8765/t.mp4 -f", "-i http://127.0.0.1:8765/t.mp4 -f"),
        ("rtsp://bob@host/x and rtsp://a:b@h2/y", "rtsp://host/x and rtsp://h2/y"),
        (
            "http://host/x?mail=a@b.com",
            "http://host/x?mail=a@b.com",
        ),  # `@` in query, no credentials
        ("http://host?u=a@b", "http://host?u=a@b"),  # `?` before `@`, host kept
        ("rtsp://bob@domain:p@ss@host/live", "rtsp://host/live"),  # `@` in password
        ("no url here", "no url here"),
    ],
)
def test_strip_url_credentials(text: str, expected: str) -> None:
    """
    Testing URL credentials (`user:pass@`) removal
    """
    assert strip_url_credentials(text) == expected


def test_logger_redacts_url_credentials() -> None:
    """
    Log messages (with or without format args) never contain URL credentials
    """
    handler = logger_handler()
    stream = io.StringIO()
    handler.setStream(stream)
    test_logger = logging.getLogger("Test_Redaction")
    test_logger.propagate = False
    test_logger.addHandler(handler)
    test_logger.setLevel(logging.DEBUG)
    try:
        test_logger.debug(
            "Executing FFmpeg command: `ffmpeg -i http://bob:s3cret@127.0.0.1:8765/t.mp4`"
        )
        test_logger.warning("Source: %s", "rtsp://bob:s3cret@10.0.0.1/stream")
        try:
            raise ValueError("cannot open rtsp://bob:s3cret@10.0.0.1/stream")
        except ValueError:
            test_logger.exception("Failed")
    finally:
        test_logger.removeHandler(handler)
    output = stream.getvalue()
    assert "s3cret" not in output
    assert "http://127.0.0.1:8765/t.mp4" in output and "rtsp://10.0.0.1/stream" in output
    assert "Traceback" in output and "cannot open rtsp://10.0.0.1/stream" in output


def test_logfile_redacts_url_credentials(tmp_path: Any) -> None:
    """
    `DEFFCODE_LOGFILE` mode never writes URL credentials either
    """
    log_file = tmp_path / "deffcode.log"
    os.environ["DEFFCODE_LOGFILE"] = str(log_file)
    try:
        handler = logger_handler()
    finally:
        os.environ.pop("DEFFCODE_LOGFILE", None)
    assert isinstance(handler, logging.FileHandler), "File handler expected"
    test_logger = logging.getLogger("Test_Redaction_File")
    test_logger.propagate = False
    test_logger.addHandler(handler)
    test_logger.setLevel(logging.DEBUG)
    try:
        test_logger.error("Failed: rtsp://bob:s3cret@10.0.0.1/stream")
    finally:
        test_logger.removeHandler(handler)
        handler.close()
    output = log_file.read_text()
    assert "s3cret" not in output and "rtsp://10.0.0.1/stream" in output


test_data = [
    (os.path.join(expanduser("~"), "deffcode.log"), logging.FileHandler("test.log")),
    (False, logging.StreamHandler()),
]


@pytest.mark.parametrize("log_filepath, handler_type", test_data)
def test_loggerhandler(log_filepath: Any, handler_type: logging.Handler) -> None:
    """
    Testing dict2Args utils function.
    """
    if log_filepath:
        os.environ["DEFFCODE_LOGFILE"] = log_filepath
    try:
        assert type(logger_handler()) is type(handler_type), "Test failed"
    except AssertionError:
        pytest.fail("Logger handler test failed!")
    finally:
        log_filepath and os.environ.pop("DEFFCODE_LOGFILE", None)


test_data = [
    {"-thread_queue_size": "512", "-f": "alsa", "-clones": 24},
    {
        "-thread_queue_size": "512",
        "-f": "alsa",
        "-clones": ["-map", "0:v:0", "-map", "1:a?"],
        "-ac": "1",
        "-ar": "48000",
        "-i": "plughw:CARD=CAMERA,DEV=0",
    },
    {
        "-thread_queue_size": "512",
        "-f": "alsa",
        "-ac": "1",
        "-ar": "48000",
        "-i": "plughw:CARD=CAMERA,DEV=0",
    },
]


@pytest.mark.parametrize("dictionary", test_data)
def test_dict2Args(dictionary: dict[str, Any]) -> None:
    """
    Testing dict2Args utils function.
    """
    result = dict2Args(dictionary)
    if result and isinstance(result, list):
        logger.debug("dict2Args converted Arguments are: {}".format(result))
    else:
        pytest.fail("Failed to complete this test!")


test_data = [
    (os.path.join(expanduser("~"), "invalid"), True),
    ("{}/Downloads/Test_videos/{}".format(tempfile.gettempdir(), "undelete.txt"), False),
]


@pytest.mark.parametrize("file_path, result", test_data)
def test_delete_file_safe(file_path: str, result: bool) -> None:
    """
    Testing delete_file_safe method
    """
    try:
        delete_file_safe(file_path)
    except Exception as e:
        if result:
            pytest.fail(str(e))
        else:
            pytest.xfail(str(e))


def test_silent_import() -> None:
    """
    Testing version is logged only with `verbose=True`, and never on import (#102)
    """
    code = "from deffcode import Sourcer; Sourcer('x', custom_ffmpeg={!r}, verbose={})"
    for verbose in (False, True):
        cmd = [sys.executable, "-c", code.format(return_static_ffmpeg(), verbose)]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        assert ("Running DeFFcode Version" in result.stderr) is verbose
