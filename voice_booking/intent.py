from __future__ import annotations

import re

from voice_booking.models import Intent


def detect_intent(message: str) -> Intent:
    lowered = message.lower()
    if re.search(r"\b(bye|goodbye|that(?:'s| is) all|end (?:the )?call)\b", lowered):
        return Intent.END
    if re.search(r"\b(human|person|someone|team member|agent|connect me)\b", lowered):
        return Intent.HUMAN_HANDOFF
    if "already visited" in lowered and re.search(r"\b(refund|complaint|unhappy)\b", lowered):
        return Intent.COMPLAINT
    if re.search(r"\b(cancel|cancellation)\b", lowered):
        return Intent.CANCELLATION
    if re.search(
        r"\b(don't want|do not want|another|different recommendation|not that one)\b", lowered
    ):
        return Intent.RECOMMENDATION_REJECTION
    if re.search(r"\b(recommend|first time|beginner)\b", lowered):
        return Intent.RECOMMENDATION
    if re.search(r"\b(what rooms|which rooms|room catalogue|experiences do you have)\b", lowered):
        return Intent.CATALOGUE
    if re.search(
        r"\b(what is an escape room|parking|food|price|cost|discount|late|age|birthday|corporate|compare|different from)\b",
        lowered,
    ):
        return Intent.FAQ
    if re.search(r"\b(slot|slots|available|availability)\b", lowered):
        return Intent.AVAILABILITY
    if re.search(r"\b(book|booking|reserve|continue|go ahead|that works|yes|okay|ok)\b", lowered):
        return Intent.BOOKING
    if re.search(r"\b(hi|hello|hey)\b", lowered):
        return Intent.GREETING
    return Intent.UNKNOWN
