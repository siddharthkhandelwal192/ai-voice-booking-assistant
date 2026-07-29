from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class Intent(StrEnum):
    GREETING = "greeting"
    BOOKING = "booking"
    RECOMMENDATION = "recommendation"
    RECOMMENDATION_REJECTION = "recommendation_rejection"
    CATALOGUE = "catalogue"
    AVAILABILITY = "availability"
    FAQ = "faq"
    HUMAN_HANDOFF = "human_handoff"
    COMPLAINT = "complaint"
    CANCELLATION = "cancellation"
    END = "end"
    UNKNOWN = "unknown"


class PaymentState(StrEnum):
    NONE = "NONE"
    RESERVED = "RESERVED"
    CONFIRMED = "CONFIRMED"


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=120)
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    response: str
    intent: Intent
    state: dict[str, object]
    route: str
    tool: str | None = None
    tool_status: str | None = None
    loop_guard_activated: bool = False
    escalation: bool = False


class VapiStyleResponse(BaseModel):
    response: str


class PaymentUpdate(BaseModel):
    paid: bool
