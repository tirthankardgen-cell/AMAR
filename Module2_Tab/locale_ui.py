"""Offline operator copy. Identifiers, patient input and source observations retain their original language."""

from functools import lru_cache
import json
from pathlib import Path

from languages import LANGUAGES


@lru_cache(maxsize=4)
def catalogue(language):
    if language not in LANGUAGES or language == "en":
        return {}
    return json.loads(
        (Path(__file__).parent / "locales" / (language + ".json")).read_text(
            encoding="utf8"
        )
    )


def translate(language, text):
    return catalogue(language).get(text, text)
