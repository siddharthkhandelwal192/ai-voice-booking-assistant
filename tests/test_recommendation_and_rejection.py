def test_first_time_customer_gets_beginner_recommendation(conversation):
    session = "DEMO-RECOMMEND-1"
    conversation.chat(session, "We are five people at Central Branch")
    result = conversation.chat(session, "It is our first time. What do you recommend?")
    assert result.state["experience"] == "Mystery Manor"
    assert "Mystery Manor" in result.response


def test_rejection_selects_a_different_experience(conversation):
    session = "DEMO-RECOMMEND-2"
    conversation.chat(session, "Five people at Central Branch")
    first = conversation.chat(session, "We are beginners. Recommend something")
    second = conversation.chat(session, "Not that one. Give me another recommendation")
    assert first.state["experience"] != second.state["experience"]
    assert first.state["experience"] in second.state["rejected_experiences"]


def test_explicit_negation_does_not_select_rejected_experience(conversation):
    session = "DEMO-RECOMMEND-3"
    conversation.chat(session, "Five people at Central Branch")
    result = conversation.chat(session, "I don't want Mistery Manor. Recommend another")
    assert result.state["experience"] != "Mystery Manor"
    assert "Mystery Manor" in result.state["rejected_experiences"]


def test_rejected_experience_is_not_immediately_recommended_again(conversation):
    session = "DEMO-RECOMMEND-4"
    conversation.chat(session, "Five people at Central Branch")
    conversation.chat(session, "Recommend a beginner room")
    second = conversation.chat(session, "different recommendation")
    third = conversation.chat(session, "different recommendation")
    assert second.state["experience"] != "Mystery Manor"
    assert third.state["experience"] not in third.state["rejected_experiences"]


def test_comparison_interrupts_pending_booking_confirmation(conversation):
    session = "DEMO-COMPARE"
    conversation.chat(session, "Five people at Central Branch")
    conversation.chat(session, "Recommend an experience")
    result = conversation.chat(session, "Compare Mystery Manor and The Hostage Room")
    assert "Mystery Manor is" in result.response
    assert "The Hostage Room is" in result.response
    assert result.route == "information"


def test_natural_acceptance_commits_recommendation_once(conversation):
    session = "DEMO-ACCEPT"
    conversation.chat(session, "Five people at Central Branch")
    recommended = conversation.chat(session, "Recommend something for first timers")
    result = conversation.chat(session, "Okay, that works")
    assert result.state["experience"] == recommended.state["experience"]
    assert "date" in result.response.lower()


def test_internal_loop_diagnostic_wording_never_reaches_customer(conversation):
    session = "DEMO-LOOP"
    first = conversation.chat(session, "hello")
    second = conversation.chat(session, "hello")
    combined = first.response + second.response
    assert "I don't want to repeat" not in combined
    assert "I may have missed" not in combined
    assert "internal" not in combined.lower()


def test_every_option_rejected_offers_branch_change_without_loop(conversation):
    session = "DEMO-ALL-REJECTED"
    state = conversation.memory.get(session)
    state.location = "South Branch"
    state.rejected_experiences.update({"The Hostage Room", "Final Countdown"})
    result = conversation.chat(session, "another recommendation")
    assert "another branch" in result.response.lower()
    assert result.loop_guard_activated is False
