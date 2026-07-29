import pytest
from fastapi.testclient import TestClient

from voice_booking.api import app, service
from voice_booking.service import ConversationService


@pytest.fixture
def conversation() -> ConversationService:
    return ConversationService()


@pytest.fixture
def client() -> TestClient:
    service.memory.reset()
    service.bookings.created.clear()
    service.bookings.create_calls = 0
    service.crm.records.clear()
    service.crm.persist_calls = 0
    service.payments._paid.clear()
    service.payments.poll_calls.clear()
    return TestClient(app)
