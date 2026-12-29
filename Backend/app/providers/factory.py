"""Select the configured provider for an explicit lookup."""

import os
from pathlib import Path

from dotenv import dotenv_values

from .base import NullProvider, ProviderDisabled
from .filesure import FileSureProvider

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


def get_provider():
    settings = dotenv_values(_ENV_FILE)
    key = os.environ.get("FILESURE_API_KEY", settings.get("FILESURE_API_KEY") or "")
    mode = os.environ.get("VERIFICATION_PROVIDER", settings.get("VERIFICATION_PROVIDER") or ("filesure" if key else "null"))
    if mode != "filesure" or not key:
        return NullProvider()
    return FileSureProvider(key)
