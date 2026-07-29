import pytest

from voice_booking.normalization import canonical_entities, normalize_transcript


@pytest.mark.parametrize(
    ("spoken", "expected"),
    [
        ("Mistery Manor", "Mystery Manor"),
        ("miss tree manor", "Mystery Manor"),
        ("Host Age Room", "The Hostage Room"),
        ("hostage room", "The Hostage Room"),
        ("East Brunch", "East Branch"),
        ("Central Brunch", "Central Branch"),
        ("South Brunch", "South Branch"),
        ("Mystery Maner", "Mystery Manor"),
    ],
)
def test_known_aliases_and_high_confidence_fuzzy_matches(spoken, expected):
    assert expected in normalize_transcript(spoken)


@pytest.mark.parametrize(
    "spoken",
    [
        "mystical manager",
        "eastern beach",
        "hostel age",
        "central bank",
    ],
)
def test_low_confidence_phrases_are_not_autocorrected(spoken):
    assert normalize_transcript(spoken) == spoken


def test_negation_is_preserved_while_entity_is_canonicalised():
    normalized = normalize_transcript("I don't want mistery manor")
    assert "don't want" in normalized.lower()
    assert "Mystery Manor" in normalized


def test_canonical_entity_extraction_returns_safe_names():
    assert canonical_entities("east brunch and host age room") == (
        "East Branch",
        "The Hostage Room",
    )
