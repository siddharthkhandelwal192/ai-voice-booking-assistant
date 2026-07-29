from __future__ import annotations

import re
from difflib import SequenceMatcher

from voice_booking.catalog import EXPERIENCES, LOCATIONS

ALIASES = {
    "mistery manor": "Mystery Manor",
    "miss tree manor": "Mystery Manor",
    "host age room": "The Hostage Room",
    "hostage room": "The Hostage Room",
    "east brunch": "East Branch",
    "central brunch": "Central Branch",
    "south brunch": "South Branch",
}


def _replace_phrase(text: str, source: str, target: str) -> str:
    return re.sub(rf"\b{re.escape(source)}\b", target, text, flags=re.IGNORECASE)


def normalize_transcript(message: str) -> str:
    normalized = " ".join(message.strip().split())
    for alias, canonical in ALIASES.items():
        normalized = _replace_phrase(normalized, alias, canonical)
    return _constrained_fuzzy_match(normalized)


def _constrained_fuzzy_match(text: str) -> str:
    lowered = text.lower()
    candidates = [*LOCATIONS, *EXPERIENCES]
    for canonical in candidates:
        canonical_lower = canonical.lower()
        if canonical_lower in lowered:
            continue
        word_count = len(canonical.split())
        words = re.findall(r"[a-z]+", lowered)
        for index in range(max(0, len(words) - word_count + 1)):
            phrase = " ".join(words[index : index + word_count])
            if SequenceMatcher(None, phrase, canonical_lower).ratio() >= 0.92:
                text = _replace_phrase(text, phrase, canonical)
                lowered = text.lower()
                break
    return text


def canonical_entities(message: str) -> tuple[str | None, str | None]:
    normalized = normalize_transcript(message)
    lowered = normalized.lower()
    location = next((item for item in LOCATIONS if item.lower() in lowered), None)
    experience = next((item for item in EXPERIENCES if item.lower() in lowered), None)
    return location, experience
