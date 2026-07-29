def _prepare_contact_confirmation(conversation, session):
    conversation.chat(
        session,
        "Book Mystery Manor at East Branch tomorrow at 2 PM for four people",
    )
    conversation.chat(session, "2 PM")
    conversation.chat(session, "Example Customer")
    conversation.chat(session, "+91 90000 00000")


def test_direct_booking_asks_only_missing_details(conversation):
    result = conversation.chat(
        "DEMO-DIRECT",
        "I want Mystery Manor tomorrow at 2 PM in East Branch for five people",
    )
    assert result.state["participants"] == 5
    assert result.state["location"] == "East Branch"
    assert result.state["experience"] == "Mystery Manor"
    assert result.state["date"] == "tomorrow"
    assert "How many" not in result.response
    assert "Which fictional branch" not in result.response


def test_availability_uses_known_state(conversation):
    session = "DEMO-AVAILABILITY"
    conversation.chat(session, "Four people at East Branch tomorrow")
    conversation.chat(session, "I want Mystery Manor")
    result = conversation.chat(session, "What slots are available?")
    assert result.tool == "availability"
    assert "2:00 PM" in result.response


def test_cross_experience_availability_returns_only_location_catalogue(conversation):
    session = "DEMO-CROSS-ROOM"
    conversation.chat(session, "Four people at South Branch tomorrow")
    result = conversation.chat(session, "Which rooms have slots?")
    assert "The Hostage Room" in result.response
    assert "Final Countdown" in result.response
    assert "Mystery Manor" not in result.response


def test_selected_slot_moves_to_contact_collection(conversation):
    session = "DEMO-SLOT"
    conversation.chat(
        session,
        "Book Mystery Manor at East Branch tomorrow at 2 PM for four people",
    )
    result = conversation.chat(session, "2 PM")
    assert result.state["selected_slot"] == "2:00 PM"
    assert "name" in result.response.lower()


def test_name_and_phone_are_collected_only_after_slot(conversation):
    session = "DEMO-CONTACT"
    initial = conversation.chat(session, "Four people at East Branch")
    assert "phone" not in initial.response.lower()
    conversation.chat(session, "Mystery Manor tomorrow")
    conversation.chat(session, "2 PM")
    name = conversation.chat(session, "Example Customer")
    assert "phone number" in name.response


def test_complete_booking_is_idempotent(conversation):
    session = "DEMO-IDEMPOTENT"
    _prepare_contact_confirmation(conversation, session)
    first = conversation.chat(session, "yes")
    second = conversation.chat(session, "yes")
    assert first.state["booking_id"] == "DEMO-BOOKING-001"
    assert second.state["booking_id"] == "DEMO-BOOKING-001"
    assert conversation.bookings.create_calls == 1


def test_crm_record_is_created_once_with_booking(conversation):
    session = "DEMO-CRM-ONCE"
    _prepare_contact_confirmation(conversation, session)
    conversation.chat(session, "yes")
    conversation.chat(session, "yes")
    assert conversation.crm.persist_calls == 1
    assert list(conversation.crm.records) == ["DEMO-BOOKING-001"]


def test_booking_response_is_truthful_about_pending_payment(conversation):
    session = "DEMO-PENDING"
    _prepare_contact_confirmation(conversation, session)
    result = conversation.chat(session, "yes")
    assert result.state["payment_state"] == "RESERVED"
    assert "reserved" in result.response.lower()
    assert "pending" in result.response.lower()
    assert "15 minutes" in result.response


def test_post_booking_availability_requires_new_experience_scope(conversation):
    session = "DEMO-POST-BOOKING-SCOPE"
    _prepare_contact_confirmation(conversation, session)
    conversation.chat(session, "yes")
    result = conversation.chat(session, "What slots are available tomorrow evening?")
    assert "Which fictional experience" in result.response


def test_unavailable_experience_does_not_invent_slots(conversation):
    session = "DEMO-NO-SLOTS"
    result = conversation.chat(
        session,
        "Book Mystery Manor at South Branch tomorrow for four people",
    )
    assert "no matching demo slots" in result.response.lower()
