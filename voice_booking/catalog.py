from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Experience:
    name: str
    beginner_friendly: bool
    child_friendly: bool
    capacity: tuple[int, int]
    price_per_person: int
    description: str


LOCATIONS = ("Central Branch", "East Branch", "South Branch")

EXPERIENCES = {
    "Mystery Manor": Experience(
        name="Mystery Manor",
        beginner_friendly=True,
        child_friendly=True,
        capacity=(2, 8),
        price_per_person=700,
        description="a story-led mystery with approachable puzzles",
    ),
    "The Hostage Room": Experience(
        name="The Hostage Room",
        beginner_friendly=False,
        child_friendly=False,
        capacity=(3, 8),
        price_per_person=750,
        description="a faster, pressure-driven rescue challenge",
    ),
    "Final Countdown": Experience(
        name="Final Countdown",
        beginner_friendly=False,
        child_friendly=True,
        capacity=(4, 10),
        price_per_person=800,
        description="a technical mission for teams that enjoy complex puzzles",
    ),
    "Signal Lost": Experience(
        name="Signal Lost",
        beginner_friendly=True,
        child_friendly=True,
        capacity=(2, 6),
        price_per_person=650,
        description="a cooperative communication adventure",
    ),
}

LOCATION_EXPERIENCES = {
    "Central Branch": ("Mystery Manor", "The Hostage Room", "Signal Lost"),
    "East Branch": ("Mystery Manor", "Final Countdown", "Signal Lost"),
    "South Branch": ("The Hostage Room", "Final Countdown"),
}

FAQS = {
    "definition": (
        "An escape-room experience is a timed team challenge where you solve clues and "
        "complete a story objective together."
    ),
    "parking": "Each fictional demo branch has on-site or nearby public parking.",
    "food": "The demo catalogue offers snack boxes and group meal add-ons.",
    "late": (
        "Please arrive 15 minutes early. A late arrival may reduce play time because the "
        "next session must start on schedule."
    ),
    "age": "Guests under 14 should attend with an adult in this fictional demo policy.",
    "birthday": "Birthday add-ons can include a reserved celebration area and snack package.",
    "corporate": "Corporate groups can request multi-room scheduling and a facilitated debrief.",
}

GROUP_DISCOUNT_PERCENT = 10
GROUP_DISCOUNT_MINIMUM = 4
