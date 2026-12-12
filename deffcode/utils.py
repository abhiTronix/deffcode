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

# Contains all the support functions/modules required by FFdecoder package

# import the necessary packages
from __future__ import annotations

import logging
import os
import re
from pathlib import Path
from typing import Any

from colorlog import ColoredFormatter

# import internal packages
from .version import __version__


def strip_url_credentials(text: str) -> str:
    """
    ## strip_url_credentials

    Removes credentials (`user:pass@`) from every URL in the given text.

    Parameters:
        text (string): text that may contain URLs

    **Returns:** The text without URL credentials.
    """
    # greedy up to the last `@` of the authority (an unencoded `@` in a password),
    # but never past `/`, `?` or `#`, so an `@` in a path or query keeps the host
    return re.sub(r"://[^\s/?#]+@", "://", text)


def redact_url_credentials(record: logging.LogRecord) -> bool:
    """
    ## redact_url_credentials

    Logging filter that removes URL credentials (`user:pass@`) from every log message.

    Parameters:
        record (logging.LogRecord): the log record to redact

    **Returns:** Always `True`, so the record is still logged.
    """
    message = record.getMessage()
    redacted = strip_url_credentials(message)
    if redacted != message:
        record.msg, record.args = redacted, None
    # tracebacks too: cache the formatted exception text, then redact it
    if record.exc_info and not record.exc_text:
        record.exc_text = logging.Formatter().formatException(record.exc_info)
    if record.exc_text:
        record.exc_text = strip_url_credentials(record.exc_text)
    return True


def logger_handler() -> logging.Handler:
    """
    ## logger_handler

    Returns the logger handler

    **Returns:** A logger handler
    """
    # logging formatter
    formatter = ColoredFormatter(
        "{green}{asctime}{reset} :: {bold_purple}{name:^13}{reset} :: {log_color}{levelname:^8}{reset} :: {bold_white}{message}",
        datefmt="%H:%M:%S",
        reset=True,
        log_colors={
            "INFO": "bold_cyan",
            "DEBUG": "bold_yellow",
            "WARNING": "bold_red,fg_thin_yellow",
            "ERROR": "bold_red",
            "CRITICAL": "bold_red,bg_white",
        },
        style="{",
    )
    # check if FFdecoder_LOGFILE defined
    file_mode = os.environ.get("DEFFCODE_LOGFILE", False)
    # define handler
    handler = logging.StreamHandler()
    if file_mode and isinstance(file_mode, str):
        file_path = os.path.abspath(file_mode)
        if (os.name == "nt" or os.access in os.supports_effective_ids) and os.access(
            os.path.dirname(file_path), os.W_OK
        ):
            file_path = (
                os.path.join(file_path, "deffcode.log") if os.path.isdir(file_path) else file_path
            )
            handler = logging.FileHandler(file_path, mode="a")
            formatter = logging.Formatter(
                "{asctime} :: {name} :: {levelname} :: {message}",
                datefmt="%H:%M:%S",
                style="{",
            )

    handler.setFormatter(formatter)
    # never log URL credentials, in console or file mode
    handler.addFilter(redact_url_credentials)
    return handler


# define logger
logger = logging.getLogger("Utilities")
logger.propagate = False
logger.addHandler(logger_handler())
logger.setLevel(logging.DEBUG)
# log current version for debugging
logger.info("Running DeFFcode Version: {}".format(str(__version__)))


def dict2Args(param_dict: dict[str, Any]) -> list[str]:
    """
    ## dict2Args

    Converts dictionary attributes to list(args)

    Parameters:
        param_dict (dict): Parameters dictionary

    **Returns:** Arguments list
    """
    args: list[str] = []
    for key in param_dict:
        if key in ["-clones"] or key.startswith("-core"):
            if isinstance(param_dict[key], list):
                args.extend(param_dict[key])
            else:
                logger.warning(
                    "{} with invalid datatype:`{}`, Skipped!".format(
                        "Core parameter" if key.startswith("-core") else "Clone",
                        param_dict[key],
                    )
                )
        else:
            args.append(key)
            args.append(str(param_dict[key]))
    return args


def delete_file_safe(file_path: str | os.PathLike[str]) -> None:
    """
    ## delete_ext_safe

    Safely deletes files at given path.

    Parameters:
        file_path (string): path to the file
    """
    try:
        dfile = Path(file_path)
        dfile.unlink(missing_ok=True)
    except Exception as e:
        logger.exception(str(e))


def validate_device_index(index: int | str | Any) -> bool:
    """
    ## validate_device_index

    Validates if given device index is valid or not? Only Integers or String of integers are valid indexes.

    Parameters:
        index (int/str): Index of the device

    **Returns:** A boolean value, confirming whether valid, or not?.
    """
    # validate index value
    if isinstance(index, int):
        # return true
        return True
    elif isinstance(index, str):
        # remove any whitespaces
        index.replace(" ", "")
        # return true
        return bool(index.isnumeric() or (index.startswith("-") and index[1:].isnumeric()))
    else:
        # return false otherwise
        return False
