from __future__ import annotations

import re

from voice_booking.catalog import (
    EXPERIENCES,
    FAQS,
    GROUP_DISCOUNT_MINIMUM,
    GROUP_DISCOUNT_PERCENT,
    LOCATION_EXPERIENCES,
)
from voice_booking.entities import extract_date, extract_time, normalize_phone, participant_update
from voice_booking.intent import detect_intent
from voice_booking.memory import InMemoryConversationStore
from voice_booking.models import ChatResponse, Intent, PaymentState
from voice_booking.normalization import canonical_entities, normalize_transcript
from voice_booking.providers import (
    MockAvailabilityProvider,
    MockBookingProvider,
    MockCRMProvider,
    MockPaymentProvider,
)
from voice_booking.state import ConversationState


class ConversationService:
    def __init__(
        self,
        *,
        memory: InMemoryConversationStore | None = None,
        availability: MockAvailabilityProvider | None = None,
        bookings: MockBookingProvider | None = None,
        payments: MockPaymentProvider | None = None,
        crm: MockCRMProvider | None = None,
    ) -> None:
        self.memory = memory or InMemoryConversationStore()
        self.availability = availability or MockAvailabilityProvider()
        self.bookings = bookings or MockBookingProvider()
        self.payments = payments or MockPaymentProvider()
        self.crm = crm or MockCRMProvider()

    def chat(self, session_id: str, raw_message: str) -> ChatResponse:
        state = self.memory.get(session_id)
        if state.ended:
            return self._result(state, Intent.END, "", "terminal")
        message = normalize_transcript(raw_message)
        intent = detect_intent(message)
        duplicate_delivery = message == state.last_customer_message
        state.duplicate_delivery = duplicate_delivery
        state.last_customer_message = message

        if intent == Intent.END:
            state.ended = True
            return self._respond(
                state, intent, "Thanks for trying the local demo. Goodbye.", "terminal"
            )
        if intent in {Intent.HUMAN_HANDOFF, Intent.COMPLAINT}:
            state.escalated = True
            state.pending_action = None
            return self._respond(
                state,
                intent,
                "I’ll hand this to a human teammate with the context collected so far.",
                "escalation",
                escalation=True,
            )
        if state.escalated:
            return self._respond(
                state,
                Intent.HUMAN_HANDOFF,
                "A human handoff is already active. I won’t continue the booking flow.",
                "escalation",
                escalation=True,
            )
        if intent == Intent.CANCELLATION:
            state.escalated = True
            state.pending_action = None
            return self._respond(
                state,
                intent,
                "I’ll connect you with a human teammate to review the cancellation safely.",
                "escalation",
                escalation=True,
            )

        location, experience = canonical_entities(message)
        if location:
            state.location = location
        if experience:
            if re.search(r"\b(don't want|do not want|not)\b", message.lower()):
                state.rejected_experiences.add(experience)
                if state.experience == experience:
                    state.experience = None
            else:
                state.experience = experience
        if not duplicate_delivery:
            self._update_participants(state, message)
            state.date = extract_date(message) or state.date
            state.preferred_time = extract_time(message) or state.preferred_time

        lowered = message.lower()
        mentioned = [name for name in EXPERIENCES if name.lower() in lowered]
        if ("compare" in lowered or "different from" in lowered) and len(mentioned) >= 2:
            first, second = mentioned[:2]
            return self._respond(
                state,
                Intent.FAQ,
                (
                    f"{first} is {EXPERIENCES[first].description}; "
                    f"{second} is {EXPERIENCES[second].description}."
                ),
                "information",
            )
        if re.search(r"\b(only asking|not booking|decide later|checking options)\b", lowered):
            state.information_only = True
        if re.search(r"\b(continue|go ahead|let's book|book it)\b", lowered):
            state.information_only = False

        direct = self._direct_answer(state, message, intent)
        if direct is not None:
            return direct
        if intent == Intent.RECOMMENDATION_REJECTION:
            return self._recommend(state, message, rejected=True)
        if intent == Intent.RECOMMENDATION:
            return self._recommend(state, message, rejected=False)
        if intent == Intent.AVAILABILITY:
            return self._availability(state, message)
        if state.pending_action == "select_slot":
            selected = self._match_slot(message)
            if selected:
                state.selected_slot = selected
                state.pending_action = None
                return self._next_booking_step(state, intent)
        if state.pending_action == "name":
            if self._valid_name(message):
                state.customer_name = self._spoken_name(message)
                state.pending_action = "phone"
                return self._respond(
                    state,
                    intent,
                    "What phone number should be used for this fictional demo booking?",
                    "qualification",
                )
            return self._respond(state, intent, "Please share the booking name.", "qualification")
        if state.pending_action == "phone":
            phone = normalize_phone(message)
            if phone:
                state.customer_phone = phone
                state.pending_action = "confirm_contact"
                return self._respond(
                    state,
                    intent,
                    f"I have the name as {state.customer_name} and the phone ending in {phone[-2:]}. Is that correct?",
                    "qualification",
                )
            return self._respond(
                state,
                intent,
                "Please share a valid 10-digit Indian demo number.",
                "qualification",
            )
        if state.pending_action == "confirm_contact" and self._is_affirmative(message):
            return self._create_booking(state, intent)

        if intent == Intent.GREETING:
            return self._respond(
                state,
                intent,
                "Hello. I can answer questions, recommend an experience, or help with a demo booking.",
                "information",
            )
        if state.information_only:
            return self._respond(
                state,
                intent,
                "Of course. Ask any question and I’ll keep this in information-only mode.",
                "information",
            )
        if intent == Intent.BOOKING or any(
            value is not None
            for value in (state.participants, state.location, state.experience, state.date)
        ):
            return self._next_booking_step(state, intent)
        return self._respond(
            state,
            Intent.UNKNOWN,
            "I can help with information, recommendations, availability, or a fictional demo booking.",
            "information",
        )

    def poll_payment(self, booking_id: str) -> PaymentState:
        if self.payments.is_paid(booking_id):
            return PaymentState.CONFIRMED
        return PaymentState.RESERVED

    def refresh_session_payment(self, session_id: str) -> PaymentState:
        state = self.memory.get(session_id)
        if not state.booking_id:
            return PaymentState.NONE
        state.payment_state = self.poll_payment(state.booking_id)
        return state.payment_state

    def _direct_answer(
        self,
        state: ConversationState,
        message: str,
        intent: Intent,
    ) -> ChatResponse | None:
        lowered = message.lower()
        if intent == Intent.CATALOGUE:
            if state.location:
                rooms = ", ".join(LOCATION_EXPERIENCES[state.location])
                text = f"The fictional experiences at {state.location} are {rooms}."
            else:
                text = "The fictional demo locations are Central Branch, East Branch, and South Branch."
            return self._respond(state, intent, text, "information")
        if intent != Intent.FAQ:
            return None
        if "what is an escape room" in lowered:
            text = FAQS["definition"]
        elif "parking" in lowered:
            text = FAQS["parking"]
        elif "food" in lowered:
            text = FAQS["food"]
        elif "late" in lowered:
            text = FAQS["late"]
        elif "birthday" in lowered:
            text = FAQS["birthday"]
        elif "corporate" in lowered:
            text = FAQS["corporate"]
        elif re.search(r"\bage\b", lowered):
            text = FAQS["age"]
        elif "price" in lowered or "cost" in lowered:
            chosen = state.experience
            if not chosen:
                text = "Which fictional experience would you like the price for?"
            else:
                price = EXPERIENCES[chosen].price_per_person
                text = f"{chosen} starts at INR {price} per person in this fictional dataset."
                if "discount" in lowered:
                    text += (
                        f" Groups of {GROUP_DISCOUNT_MINIMUM} or more receive a "
                        f"{GROUP_DISCOUNT_PERCENT}% demo discount; discounts do not stack."
                    )
        elif "discount" in lowered:
            text = (
                f"Groups of {GROUP_DISCOUNT_MINIMUM} or more receive a "
                f"{GROUP_DISCOUNT_PERCENT}% fictional demo discount. Discounts do not stack."
            )
        else:
            return None
        return self._respond(state, intent, text, "information")

    def _recommend(
        self,
        state: ConversationState,
        message: str,
        *,
        rejected: bool,
    ) -> ChatResponse:
        if rejected and state.experience:
            state.rejected_experiences.add(state.experience)
            state.experience = None
        options = LOCATION_EXPERIENCES.get(state.location, tuple(EXPERIENCES))
        suitable = [
            name
            for name in options
            if name not in state.rejected_experiences
            and (EXPERIENCES[name].beginner_friendly or "experienced" in message.lower())
        ]
        if not suitable:
            suitable = [name for name in options if name not in state.rejected_experiences]
        if not suitable:
            return self._respond(
                state,
                Intent.RECOMMENDATION,
                "You have rejected every matching fictional option. Would you like another branch?",
                "recommendation",
            )
        state.experience = suitable[0]
        detail = EXPERIENCES[state.experience]
        return self._respond(
            state,
            Intent.RECOMMENDATION,
            f"I recommend {detail.name} because it is {detail.description}.",
            "recommendation",
        )

    def _availability(self, state: ConversationState, message: str) -> ChatResponse:
        if not state.location:
            return self._respond(
                state,
                Intent.AVAILABILITY,
                "Which fictional branch should I check?",
                "availability",
            )
        if not state.date:
            return self._respond(
                state,
                Intent.AVAILABILITY,
                "What date should I check?",
                "availability",
            )
        participants = state.participants or 2
        if state.booking_id and canonical_entities(message)[1] is None:
            return self._respond(
                state,
                Intent.AVAILABILITY,
                "Which fictional experience should I check for this new availability question?",
                "availability",
            )
        asks_cross_room = "which rooms" in message.lower() or state.experience is None
        if asks_cross_room:
            available = self.availability.experiences_with_slots(
                location=state.location,
                date=state.date,
                participants=participants,
            )
            summary = "; ".join(f"{name}: {', '.join(slots)}" for name, slots in available.items())
            return self._respond(
                state,
                Intent.AVAILABILITY,
                f"Verified demo availability: {summary}.",
                "availability",
                tool="availability",
                tool_status="ok",
            )
        slots = self.availability.slots(
            location=state.location,
            experience=state.experience,
            date=state.date,
            participants=participants,
        )
        if not slots:
            return self._respond(
                state,
                Intent.AVAILABILITY,
                "That fictional experience has no matching demo slots.",
                "availability",
                tool="availability",
                tool_status="ok",
            )
        state.pending_action = "select_slot"
        return self._respond(
            state,
            Intent.AVAILABILITY,
            f"Available demo slots are {', '.join(slots)}. Which one works?",
            "availability",
            tool="availability",
            tool_status="ok",
        )

    def _next_booking_step(self, state: ConversationState, intent: Intent) -> ChatResponse:
        if state.participants is None:
            return self._respond(state, intent, "How many people are joining?", "qualification")
        if state.location is None:
            return self._respond(
                state, intent, "Which fictional branch would you like?", "qualification"
            )
        if state.experience is None:
            return self._respond(
                state,
                intent,
                "Do you have a fictional experience in mind, or would you like a recommendation?",
                "qualification",
            )
        if state.date is None:
            return self._respond(state, intent, "What date would you like?", "qualification")
        if state.selected_slot is None:
            return self._availability(state, f"availability for {state.experience}")
        if state.customer_name is None:
            state.pending_action = "name"
            return self._respond(
                state, intent, "What name should I use for the demo booking?", "qualification"
            )
        if state.customer_phone is None:
            state.pending_action = "phone"
            return self._respond(
                state,
                intent,
                "What phone number should I use for the demo booking?",
                "qualification",
            )
        if state.pending_action != "confirm_contact":
            state.pending_action = "confirm_contact"
            return self._respond(
                state,
                intent,
                f"I have the name as {state.customer_name} and the phone ending in {state.customer_phone[-2:]}. Is that correct?",
                "qualification",
            )
        return self._respond(state, intent, "Please confirm the booking details.", "qualification")

    def _create_booking(self, state: ConversationState, intent: Intent) -> ChatResponse:
        result = self.bookings.create(
            idempotency_key=state.session_id,
            location=state.location or "",
            experience=state.experience or "",
            date=state.date or "",
            slot=state.selected_slot or "",
            participants=state.participants or 0,
            customer_name=state.customer_name or "",
            customer_phone=state.customer_phone or "",
        )
        state.booking_id = result.booking_id
        state.payment_url = result.payment_url
        state.payment_state = PaymentState.RESERVED
        state.pending_action = None
        self.crm.persist(result.booking_id, state.public_dict())
        return self._respond(
            state,
            intent,
            (
                "Your fictional slot is reserved. A demo payment link is available for "
                f"{result.payment_deadline_minutes} minutes. Payment is still pending."
            ),
            "booking",
            tool="booking",
            tool_status="ok",
        )

    @staticmethod
    def _update_participants(state: ConversationState, message: str) -> None:
        update = participant_update(message)
        if not update:
            return
        mode, value, adults, children = update
        if mode == "absolute":
            state.participants = value
            state.adults = adults
            state.children = children
        else:
            state.participants = max(1, (state.participants or 0) + value)
            state.adults = None
            state.children = None

    @staticmethod
    def _match_slot(message: str) -> str | None:
        preferred = extract_time(message)
        if preferred and re.match(r"\d", preferred):
            return preferred
        return None

    @staticmethod
    def _valid_name(message: str) -> bool:
        words = re.findall(r"[A-Za-z]+", message)
        return bool(words) and not ConversationService._is_affirmative(message)

    @staticmethod
    def _spoken_name(message: str) -> str:
        cleaned = re.sub(r"(?i)^(?:it(?:'s| is)|my name is)\s+", "", message).strip(" .")
        return cleaned.title()

    @staticmethod
    def _is_affirmative(message: str) -> bool:
        return message.strip().lower() in {"yes", "yes it is", "correct", "right", "that's correct"}

    def _respond(
        self,
        state: ConversationState,
        intent: Intent,
        text: str,
        route: str,
        *,
        tool: str | None = None,
        tool_status: str | None = None,
        escalation: bool = False,
    ) -> ChatResponse:
        loop = bool(
            text
            and state.last_response
            and text == state.last_response
            and state.duplicate_delivery
        )
        if loop:
            text = "Could you clarify the latest detail you want me to handle?"
        state.last_response = text
        return self._result(
            state,
            intent,
            text,
            route,
            tool=tool,
            tool_status=tool_status,
            loop=loop,
            escalation=escalation,
        )

    @staticmethod
    def _result(
        state: ConversationState,
        intent: Intent,
        text: str,
        route: str,
        *,
        tool: str | None = None,
        tool_status: str | None = None,
        loop: bool = False,
        escalation: bool = False,
    ) -> ChatResponse:
        return ChatResponse(
            response=text,
            intent=intent,
            state=state.public_dict(),
            route=route,
            tool=tool,
            tool_status=tool_status,
            loop_guard_activated=loop,
            escalation=escalation or state.escalated,
        )
