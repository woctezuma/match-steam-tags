import logging

from .download import download
from .load import load

__all__ = ["download", "load"]

logging.basicConfig(format="%(message)s", level=logging.INFO)
