import pytest


@pytest.mark.parametrize(
    ("message", "route", "fragment"),
    [
        ("Hello", "information", "Hello"),
        ("What rooms do you have?", "information", "fictional demo locations"),
        ("What rooms do you have at Central Branch?", "information", "Mystery Manor"),
        ("What rooms do you have at South Branch?", "information", "Final Countdown"),
        ("What is an escape room?", "information", "team challenge"),
        ("Do you have parking?", "information", "parking"),
        ("What food is available?", "information", "snack"),
        ("What is the age policy?", "information", "under 14"),
        ("What is the birthday package?", "information", "Birthday"),
        ("This is a corporate group", "information", "Corporate"),
        ("I will be late", "information", "15 minutes"),
        ("Connect me to a human", "escalation", "human"),
        ("Cancel my booking", "escalation", "cancellation"),
    ],
)
def test_direct_route_matrix(conversation, message, route, fragment):
    result = conversation.chat(f"DEMO-MATRIX-{message}", message)
    assert result.route == route
    assert fragment.lower() in result.response.lower()


@pytest.mark.parametrize(
    ("opening", "expected_participants", "expected_location"),
    [
        ("Two people at Central Branch", 2, "Central Branch"),
        ("Three people at East Branch", 3, "East Branch"),
        ("Four people at South Branch", 4, "South Branch"),
        ("Five adults at East Branch", 5, "East Branch"),
        ("Two adults and two kids at Central Branch", 4, "Central Branch"),
        ("make it six at South Branch", 6, "South Branch"),
    ],
)
def test_state_extraction_matrix(conversation, opening, expected_participants, expected_location):
    result = conversation.chat(f"DEMO-STATE-{opening}", opening)
    assert result.state["participants"] == expected_participants
    assert result.state["location"] == expected_location


@pytest.mark.parametrize(
    "phrase",
    [
        "yes",
        "okay",
        "go ahead",
        "that works",
        "continue",
    ],
)
def test_natural_progress_phrases_do_not_reset_known_state(conversation, phrase):
    session = f"DEMO-NATURAL-{phrase}"
    conversation.chat(session, "Four people at East Branch")
    result = conversation.chat(session, phrase)
    assert result.state["participants"] == 4
    assert result.state["location"] == "East Branch"


@pytest.mark.parametrize(
    "question",
    [
        "Do you have parking?",
        "What food do you have?",
        "What is the price?",
        "I will be late",
        "What is the age policy?",
    ],
)
def test_mid_booking_questions_preserve_state(conversation, question):
    session = f"DEMO-MID-{question}"
    conversation.chat(
        session,
        "Book Mystery Manor at East Branch tomorrow for five people",
    )
    result = conversation.chat(session, question)
    assert result.state["participants"] == 5
    assert result.state["location"] == "East Branch"
    assert result.state["experience"] == "Mystery Manor"
    assert result.state["date"] == "tomorrow"


@pytest.mark.parametrize(
    "forbidden",
    [
        "I don't want to repeat",
        "I may have missed",
        "planner",
        "internal diagnostic",
        "state machine error",
    ],
)
def test_customer_responses_suppress_internal_diagnostics(conversation, forbidden):
    responses = [
        conversation.chat(f"DEMO-DIAG-{forbidden}", "Hello").response,
        conversation.chat(f"DEMO-DIAG-{forbidden}", "Hello").response,
    ]
    assert forbidden.lower() not in " ".join(responses).lower()
