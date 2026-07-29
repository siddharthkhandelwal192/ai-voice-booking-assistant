from __future__ import annotations

import re

NUMBER_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
}


def _number(value: str) -> int:
    return int(value) if value.isdigit() else NUMBER_WORDS[value.lower()]


def participant_update(message: str) -> tuple[str, int, int | None, int | None] | None:
    lowered = message.lower()
    token = r"(\d+|" + "|".join(NUMBER_WORDS) + r")"
    adults_match = re.search(rf"\b{token}\s+adults?\b", lowered)
    children_match = re.search(rf"\b{token}\s+(?:kids?|child|children)\b", lowered)
    if adults_match or children_match:
        adults = _number(adults_match.group(1)) if adults_match else 0
        children = _number(children_match.group(1)) if children_match else 0
        return "absolute", adults + children, adults, children
    total_match = re.search(rf"\b(?:make it|total(?: of)?|we are|we're|for)\s+{token}\b", lowered)
    if total_match:
        return "absolute", _number(total_match.group(1)), None, None
    add_match = re.search(rf"\b(?:add|plus)\s+{token}\b|\b{token}\s+more\b", lowered)
    if add_match:
        value = next(group for group in add_match.groups() if group)
        return "delta", _number(value), None, None
    remove_match = re.search(
        rf"\b(?:remove|minus)\s+{token}\b|\b{token}\s+(?:person|friend|guest)\s+cancelled\b",
        lowered,
    )
    if remove_match:
        value = next(group for group in remove_match.groups() if group)
        return "delta", -_number(value), None, None
    people_match = re.search(rf"\b{token}\s+(?:people|players|guests|friends)\b", lowered)
    if people_match:
        return "absolute", _number(people_match.group(1)), None, None
    return None


def extract_date(message: str) -> str | None:
    lowered = message.lower()
    if "tomorrow" in lowered:
        return "tomorrow"
    match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", message)
    return match.group(1) if match else None


def extract_time(message: str) -> str | None:
    lowered = message.lower()
    match = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b", lowered)
    if match:
        hour = int(match.group(1))
        minute = match.group(2) or "00"
        return f"{hour}:{minute} {match.group(3).upper()}"
    for period in ("morning", "afternoon", "evening"):
        if period in lowered:
            return period
    return None


def normalize_phone(message: str) -> str | None:
    digits = "".join(re.findall(r"\d", message))
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10 and digits[0] in "6789":
        return f"+91{digits}"
    return None
