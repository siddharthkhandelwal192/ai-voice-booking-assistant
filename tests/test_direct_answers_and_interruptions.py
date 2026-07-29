import pytest


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("What is an escape room?", "timed team challenge"),
        ("Do you have parking?", "parking"),
        ("What food do you have?", "snack boxes"),
        ("What is the age policy?", "under 14"),
        ("I will be late", "15 minutes early"),
        ("What do you offer for a birthday?", "Birthday add-ons"),
        ("This is a corporate group", "Corporate groups"),
    ],
)
def test_direct_faqs_are_answered_without_starting_qualification(conversation, question, expected):
    result = conversation.chat(f"DEMO-FAQ-{expected}", question)
    assert expected.lower() in result.response.lower()
    assert result.route == "information"
    assert "How many" not in result.response


def test_room_catalogue_does_not_require_date(conversation):
    result = conversation.chat("DEMO-CATALOGUE", "What rooms do you have at East Branch?")
    assert "Mystery Manor" in result.response
    assert "Final Countdown" in result.response
    assert "What date" not in result.response


def test_information_only_mode_suspends_booking_qualification(conversation):
    session = "DEMO-INFO-ONLY"
    conversation.chat(session, "I want to book for four people at East Branch")
    result = conversation.chat(session, "I'm only asking. I am not booking now.")
    assert result.state["information_only"] is True
    assert result.route == "information"


def test_information_only_mode_can_resume_booking(conversation):
    session = "DEMO-INFO-RESUME"
    conversation.chat(session, "Four people at East Branch")
    conversation.chat(session, "I'm checking options and not booking")
    result = conversation.chat(session, "Okay, continue")
    assert result.state["information_only"] is False
    assert "experience" in result.response.lower()


def test_booking_state_survives_parking_food_and_price_interruptions(conversation):
    session = "DEMO-INTERRUPT"
    conversation.chat(
        session,
        "Book Mystery Manor at East Branch tomorrow at 2 PM for five people",
    )
    parking = conversation.chat(session, "Does East Branch have parking?")
    food = conversation.chat(session, "What food do you have?")
    price = conversation.chat(session, "What is the price?")
    for result in (parking, food, price):
        assert result.state["participants"] == 5
        assert result.state["location"] == "East Branch"
        assert result.state["experience"] == "Mystery Manor"
        assert result.state["date"] == "tomorrow"


def test_price_does_not_mention_discount_unless_asked(conversation):
    session = "DEMO-PRICE"
    conversation.chat(session, "I am interested in Mystery Manor")
    result = conversation.chat(session, "What is the price?")
    assert "INR 700" in result.response
    assert "discount" not in result.response.lower()


def test_price_and_discount_are_answered_together_when_both_are_asked(conversation):
    session = "DEMO-PRICE-DISCOUNT"
    conversation.chat(session, "I am interested in Mystery Manor")
    result = conversation.chat(session, "What is the price and is there a discount?")
    assert "INR 700" in result.response
    assert "10%" in result.response
    assert "do not stack" in result.response
