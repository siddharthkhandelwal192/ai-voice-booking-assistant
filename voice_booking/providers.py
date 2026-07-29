from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from voice_booking.catalog import LOCATION_EXPERIENCES


@dataclass(frozen=True)
class BookingResult:
    booking_id: str
    payment_url: str
    payment_deadline_minutes: int


class AvailabilityProvider(Protocol):
    def slots(
        self,
        *,
        location: str,
        experience: str,
        date: str,
        participants: int,
    ) -> list[str]: ...

    def experiences_with_slots(
        self,
        *,
        location: str,
        date: str,
        participants: int,
    ) -> dict[str, list[str]]: ...


class BookingProvider(Protocol):
    def create(
        self,
        *,
        idempotency_key: str,
        location: str,
        experience: str,
        date: str,
        slot: str,
        participants: int,
        customer_name: str,
        customer_phone: str,
    ) -> BookingResult: ...


class PaymentProvider(Protocol):
    def is_paid(self, booking_id: str) -> bool: ...


class CRMProvider(Protocol):
    def persist(self, booking_id: str, payload: dict[str, object]) -> None: ...


class VoiceProvider(Protocol):
    def deliver(self, response: str) -> str: ...


class MockAvailabilityProvider:
    DEFAULT_SLOTS = ("11:00 AM", "2:00 PM", "4:30 PM", "6:30 PM")

    def slots(
        self,
        *,
        location: str,
        experience: str,
        date: str,
        participants: int,
    ) -> list[str]:
        if experience not in LOCATION_EXPERIENCES.get(location, ()):
            return []
        return list(self.DEFAULT_SLOTS)

    def experiences_with_slots(
        self,
        *,
        location: str,
        date: str,
        participants: int,
    ) -> dict[str, list[str]]:
        return {
            experience: list(self.DEFAULT_SLOTS)
            for experience in LOCATION_EXPERIENCES.get(location, ())
        }


class MockBookingProvider:
    def __init__(self) -> None:
        self.created: dict[str, BookingResult] = {}
        self.create_calls = 0

    def create(self, *, idempotency_key: str, **_: object) -> BookingResult:
        if idempotency_key not in self.created:
            self.create_calls += 1
            sequence = len(self.created) + 1
            self.created[idempotency_key] = BookingResult(
                booking_id=f"DEMO-BOOKING-{sequence:03d}",
                payment_url=f"https://example.com/demo-checkout/{sequence:03d}",
                payment_deadline_minutes=15,
            )
        return self.created[idempotency_key]


class MockPaymentProvider:
    def __init__(self) -> None:
        self._paid: set[str] = set()
        self.poll_calls: dict[str, int] = {}

    def is_paid(self, booking_id: str) -> bool:
        self.poll_calls[booking_id] = self.poll_calls.get(booking_id, 0) + 1
        return booking_id in self._paid

    def mark_paid(self, booking_id: str) -> None:
        self._paid.add(booking_id)


class MockCRMProvider:
    def __init__(self) -> None:
        self.records: dict[str, dict[str, object]] = {}
        self.persist_calls = 0

    def persist(self, booking_id: str, payload: dict[str, object]) -> None:
        if booking_id not in self.records:
            self.persist_calls += 1
            self.records[booking_id] = payload.copy()


class PassthroughVoiceProvider:
    def deliver(self, response: str) -> str:
        return response
