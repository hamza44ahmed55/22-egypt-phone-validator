"""Turning what somebody typed into digits, without guessing at the meaning.

People paste numbers with spaces, dashes, brackets, a country code, and digits
from the Arabic-Indic or Persian sets. All of that is the same number. What is
not the same number is a digit that is missing or one too many, so this module
never pads and never trims: it only strips what carries no meaning.
"""

from __future__ import annotations

import re

ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
PERSIAN = "۰۱۲۳۴۵۶۷۸۹"
TRANSLATION = {ord(character): str(index) for index, character in enumerate(ARABIC_INDIC)}
TRANSLATION.update({ord(character): str(index) for index, character in enumerate(PERSIAN)})

SEPARATORS = re.compile(r"[\s\-.()\[\]/]+")


def to_ascii_digits(text: str) -> str:
    return text.translate(TRANSLATION)


def normalise(text: str) -> str:
    """The national form of what was typed: digits only, starting with 0.

    +20 101 234 5678, 0020 101 234 5678 and 201012345678 are the same number, and
    all three come out as 01012345678. Anything that is not a digit or a separator
    is left in place so the caller can say what it is rather than silently drop it.
    """
    if text is None:
        return ""
    cleaned = to_ascii_digits(str(text)).strip()
    cleaned = SEPARATORS.sub("", cleaned)
    if cleaned.startswith("+"):
        cleaned = cleaned[1:]
    if cleaned.startswith("00"):
        cleaned = cleaned[2:]
    if cleaned.startswith("20") and len(cleaned) >= 10:
        cleaned = cleaned[2:]
        if not cleaned.startswith("0"):
            cleaned = "0" + cleaned
    return cleaned
