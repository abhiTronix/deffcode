"""DeFFcode - High-performance Real-time Video frames Generator for generating blazingly fast video frames in python."""

__author__ = "Abhishek Thakur (@abhiTronix) <abhi.una12@gmail.com>"

from .ffdecoder import FFdecoder
from .sourcer import Sourcer
from .version import __version__

__all__ = ["FFdecoder", "Sourcer", "__version__"]
