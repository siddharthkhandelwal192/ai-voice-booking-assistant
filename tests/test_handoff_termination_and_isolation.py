import pytest


@pytest.mark.parametrize(
    "utterance",
    [
        "Please connect me to a human",
        "I want to speak with a person",
        "Get me a team member",
        "Can I talk to an agent?",
    ],
)
def test_explicit_human_request_escalates(utterance, conversation):
    result = conversation.chat(f"DEMO-HANDOFF-{utterance}", utterance)
    assert result.escalation is True
    assert result.route == "escalation"


def test_post_visit_refund_complaint_uses_handoff_not_cancellation_policy(conversation):
    result = conversation.chat(
        "DEMO-REFUND",
        "I already visited and I am unhappy. I want a refund.",
    )
    assert result.escalation is True
    assert "human teammate" in result.response
    assert "cancellation policy" not in result.response.lower()


def test_escalation_is_terminal_for_normal_qualification(conversation):
    session = "DEMO-TERMINAL-HANDOFF"
    conversation.chat(session, "Connect me to a human")
    result = conversation.chat(session, "There are five people at East Branch")
    assert result.escalation is True
    assert "How many" not in result.response
    assert result.state["participants"] is None


def test_cancellation_routes_to_safe_handoff(conversation):
    result = conversation.chat("DEMO-CANCEL", "Cancel my booking")
    assert result.escalation is True
    assert "review the cancellation safely" in result.response


def test_goodbye_marks_session_ended(conversation):
    result = conversation.chat("DEMO-END", "Goodbye")
    assert result.state["ended"] is True
    assert result.route == "terminal"


def test_no_post_call_assistant_output_after_end(conversation):
    session = "DEMO-NO-POST-CALL"
    conversation.chat(session, "That is all, goodbye")
    result = conversation.chat(session, "hello again")
    assert result.response == ""
    assert result.state["ended"] is True


def test_sessions_do_not_leak_state(conversation):
    conversation.chat("DEMO-SESSION-A", "Five people at East Branch")
    second = conversation.chat("DEMO-SESSION-B", "Hello")
    assert second.state["participants"] is None
    assert second.state["location"] is None


def test_reset_removes_only_requested_session(conversation):
    conversation.chat("DEMO-RESET-A", "Five people at East Branch")
    conversation.chat("DEMO-RESET-B", "Three people at South Branch")
    conversation.memory.reset("DEMO-RESET-A")
    assert conversation.memory.get("DEMO-RESET-A").participants is None
    assert conversation.memory.get("DEMO-RESET-B").participants == 3
