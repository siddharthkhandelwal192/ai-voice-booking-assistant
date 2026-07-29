from voice_booking.models import PaymentState


def _book(conversation, session="DEMO-PAYMENT"):
    conversation.chat(
        session,
        "Book Mystery Manor at East Branch tomorrow at 2 PM for four people",
    )
    conversation.chat(session, "2 PM")
    conversation.chat(session, "Example Customer")
    conversation.chat(session, "+91 90000 00000")
    return conversation.chat(session, "yes")


def test_reserved_state_precedes_payment(conversation):
    result = _book(conversation)
    assert result.state["payment_state"] == PaymentState.RESERVED.value


def test_payment_poll_uses_booking_id(conversation):
    result = _book(conversation)
    booking_id = result.state["booking_id"]
    assert conversation.poll_payment(booking_id) == PaymentState.RESERVED
    assert conversation.payments.poll_calls[booking_id] == 1


def test_paid_transition_becomes_confirmed(conversation):
    result = _book(conversation)
    booking_id = result.state["booking_id"]
    conversation.payments.mark_paid(booking_id)
    assert conversation.refresh_session_payment("DEMO-PAYMENT") == PaymentState.CONFIRMED
    assert conversation.memory.get("DEMO-PAYMENT").payment_state == PaymentState.CONFIRMED


def test_payment_url_is_synthetic_and_separate_from_booking_id(conversation):
    result = _book(conversation)
    assert result.state["payment_url"].startswith("https://example.com/demo-checkout/")
    assert result.state["booking_id"] not in result.state["payment_url"]


def test_repeated_payment_poll_does_not_create_booking_or_crm_record(conversation):
    result = _book(conversation)
    booking_id = result.state["booking_id"]
    conversation.poll_payment(booking_id)
    conversation.poll_payment(booking_id)
    assert conversation.bookings.create_calls == 1
    assert conversation.crm.persist_calls == 1


def test_crm_payload_masks_phone(conversation):
    result = _book(conversation)
    record = conversation.crm.records[result.state["booking_id"]]
    assert record["customer_phone"].startswith("********")
    assert "+919000000000" not in str(record)


def test_each_session_has_independent_booking_id(conversation):
    first = _book(conversation, "DEMO-PAYMENT-A")
    second = _book(conversation, "DEMO-PAYMENT-B")
    assert first.state["booking_id"] != second.state["booking_id"]
    assert conversation.bookings.create_calls == 2


def test_no_manual_timeout_cancellation_exists_in_mock_payment_flow(conversation):
    result = _book(conversation)
    assert conversation.poll_payment(result.state["booking_id"]) == PaymentState.RESERVED
    assert conversation.memory.get("DEMO-PAYMENT").booking_id is not None
