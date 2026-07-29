import pytest

from voice_booking.entities import normalize_phone, participant_update


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("We are four people", ("absolute", 4, None, None)),
        ("We're six", ("absolute", 6, None, None)),
        ("for 5 guests", ("absolute", 5, None, None)),
        ("two adults and two kids", ("absolute", 4, 2, 2)),
        ("three adults and one child", ("absolute", 4, 3, 1)),
        ("make it eight", ("absolute", 8, None, None)),
        ("total of seven", ("absolute", 7, None, None)),
        ("add two", ("delta", 2, None, None)),
        ("two more", ("delta", 2, None, None)),
        ("plus one", ("delta", 1, None, None)),
        ("remove one", ("delta", -1, None, None)),
        ("one person cancelled", ("delta", -1, None, None)),
    ],
)
def test_participant_update_semantics(message, expected):
    assert participant_update(message) == expected


def test_relative_updates_apply_once_for_duplicate_transport_delivery(conversation):
    conversation.chat("DEMO-SESSION-PARTICIPANTS", "We are three people")
    conversation.chat("DEMO-SESSION-PARTICIPANTS", "add two")
    duplicate = conversation.chat("DEMO-SESSION-PARTICIPANTS", "add two")
    assert duplicate.state["participants"] == 5


def test_explicit_total_overrides_prior_delta(conversation):
    conversation.chat("DEMO-SESSION-TOTAL", "We are three people")
    conversation.chat("DEMO-SESSION-TOTAL", "add two")
    result = conversation.chat("DEMO-SESSION-TOTAL", "make it six")
    assert result.state["participants"] == 6


@pytest.mark.parametrize(
    ("spoken", "expected"),
    [
        ("9000000000", "+919000000000"),
        ("+91 90000 00000", "+919000000000"),
        ("91 90000 00000", "+919000000000"),
        ("09000000000", "+919000000000"),
    ],
)
def test_synthetic_indian_phone_normalisation(spoken, expected):
    assert normalize_phone(spoken) == expected


@pytest.mark.parametrize("spoken", ["123", "5000000000", "not a number"])
def test_invalid_phone_is_rejected(spoken):
    assert normalize_phone(spoken) is None
