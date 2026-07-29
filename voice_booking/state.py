from __future__ import annotations

from dataclasses import asdict, dataclass, field

from voice_booking.models import PaymentState


@dataclass
class ConversationState:
    session_id: str
    participants: int | None = None
    adults: int | None = None
    children: int | None = None
    location: str | None = None
    experience: str | None = None
    date: str | None = None
    preferred_time: str | None = None
    selected_slot: str | None = None
    customer_name: str | None = None
    customer_phone: str | None = None
    rejected_experiences: set[str] = field(default_factory=set)
    information_only: bool = False
    pending_action: str | None = None
    payment_state: PaymentState = PaymentState.NONE
    booking_id: str | None = None
    payment_url: str | None = None
    escalated: bool = False
    ended: bool = False
    last_customer_message: str | None = None
    duplicate_delivery: bool = False
    last_response: str | None = None

    def public_dict(self) -> dict[str, object]:
        data = asdict(self)
        data.pop("last_customer_message")
        data.pop("duplicate_delivery")
        data.pop("last_response")
        data["rejected_experiences"] = sorted(self.rejected_experiences)
        data["payment_state"] = self.payment_state.value
        if data["customer_phone"]:
            data["customer_phone"] = "********" + str(data["customer_phone"])[-2:]
        return data
