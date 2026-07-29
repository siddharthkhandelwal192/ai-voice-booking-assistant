from __future__ import annotations

from fastapi import FastAPI, HTTPException

from voice_booking.models import (
    ChatRequest,
    ChatResponse,
    PaymentState,
    PaymentUpdate,
    VapiStyleResponse,
)
from voice_booking.service import ConversationService

app = FastAPI(
    title="AI Voice Booking Assistant — Portfolio Demo",
    version="1.0.0",
    description="Synthetic local API. No production provider access is included.",
)
service = ConversationService()


@app.get("/health", tags=["Operations"])
def health() -> dict[str, str]:
    return {"status": "healthy", "mode": "synthetic-demo"}


@app.post("/chat", response_model=ChatResponse, tags=["Conversation"])
def chat(request: ChatRequest) -> ChatResponse:
    return service.chat(request.session_id, request.message)


@app.post("/vapi/chat", response_model=VapiStyleResponse, tags=["Conversation"])
def voice_transport_chat(request: ChatRequest) -> VapiStyleResponse:
    result = service.chat(request.session_id, request.message)
    return VapiStyleResponse(response=result.response)


@app.post("/demo/reset/{session_id}", tags=["Demo"])
def reset_session(session_id: str) -> dict[str, str]:
    service.memory.reset(session_id)
    return {"status": "reset", "session_id": session_id}


@app.get("/demo/bookings", tags=["Demo"])
def demo_bookings() -> dict[str, object]:
    return {"bookings": service.bookings.created, "count": service.bookings.create_calls}


@app.get("/demo/crm", tags=["Demo"])
def demo_crm() -> dict[str, object]:
    return {"records": service.crm.records, "count": service.crm.persist_calls}


@app.post("/demo/payment/{booking_id}", tags=["Demo"])
def update_demo_payment(booking_id: str, update: PaymentUpdate) -> dict[str, str]:
    if booking_id not in {result.booking_id for result in service.bookings.created.values()}:
        raise HTTPException(status_code=404, detail="Unknown synthetic booking")
    if update.paid:
        service.payments.mark_paid(booking_id)
    state: PaymentState = service.poll_payment(booking_id)
    return {"booking_id": booking_id, "payment_state": state.value}
