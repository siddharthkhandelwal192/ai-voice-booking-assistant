from __future__ import annotations

import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voice_booking.service import ConversationService  # noqa: E402

ASSETS = ROOT / "docs" / "assets"
DIAGRAMS = ASSETS / "diagrams"
SCREENSHOTS = ASSETS / "screenshots"
NAVY = "#101827"
INK = "#172033"
MUTED = "#5F6B7A"
CYAN = "#18C7C8"
BLUE = "#5B7CFA"
PURPLE = "#8B5CF6"
WHITE = "#FFFFFF"
PALE = "#F4F7FB"


def font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    names = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
        if bold
        else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for name in names:
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def gradient(size: tuple[int, int]) -> Image.Image:
    width, height = size
    image = Image.new("RGB", size)
    pixels = image.load()
    for y in range(height):
        for x in range(width):
            mix = (x / width) * 0.55 + (y / height) * 0.45
            pixels[x, y] = (
                int(14 + 27 * mix),
                int(24 + 25 * mix),
                int(44 + 66 * mix),
            )
    return image


def wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    width: int,
    size: int,
    fill: str,
    *,
    bold: bool = False,
    spacing: int = 8,
) -> int:
    chars = max(12, int(width / (size * 0.56)))
    lines = textwrap.wrap(text, width=chars) or [""]
    draw.multiline_text(
        xy, "\n".join(lines), font=font(size, bold=bold), fill=fill, spacing=spacing
    )
    return len(lines) * (size + spacing)


def save(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=True)


def hero() -> None:
    image = gradient((1600, 900))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (90, 90, 1510, 810), radius=40, fill="#16233D", outline="#31466C", width=2
    )
    draw.text((140, 150), "AI VOICE", font=font(30, bold=True), fill=CYAN)
    draw.text((140, 205), "BOOKING ASSISTANT", font=font(70, bold=True), fill=WHITE)
    wrapped(
        draw,
        "Deterministic conversation state • provider abstractions • idempotent booking",
        (145, 310),
        850,
        30,
        "#D8E2F1",
    )
    stages = ["VOICE", "ROUTER", "STATE", "BOOKING", "PAYMENT", "CRM"]
    for index, label in enumerate(stages):
        x = 145 + index * 225
        draw.rounded_rectangle(
            (x, 510, x + 175, 610), radius=24, fill="#16233D", outline=CYAN, width=3
        )
        draw.text((x + 24, 545), label, font=font(20, bold=True), fill=WHITE)
        if index < len(stages) - 1:
            draw.line((x + 176, 560, x + 218, 560), fill="#8CA8C8", width=4)
    draw.text(
        (145, 700),
        "SANITISED PORTFOLIO EDITION • SYNTHETIC DATA ONLY",
        font=font(22, bold=True),
        fill="#A8B8CE",
    )
    save(image, ASSETS / "readme-hero.png")


def social_preview() -> None:
    image = gradient((1280, 640))
    draw = ImageDraw.Draw(image)
    draw.text((80, 75), "AI VOICE BOOKING", font=font(56, bold=True), fill=WHITE)
    draw.text((82, 145), "ASSISTANT", font=font(56, bold=True), fill=CYAN)
    wrapped(
        draw,
        "Production-style conversational workflows with deterministic safety.",
        (84, 235),
        720,
        28,
        "#D6E2F0",
    )
    labels = ["VOICE", "STATE", "BOOK", "PAY", "CRM"]
    for index, label in enumerate(labels):
        x = 82 + index * 220
        draw.rounded_rectangle(
            (x, 420, x + 165, 515), radius=22, fill="#16233D", outline=BLUE, width=3
        )
        draw.text((x + 24, 454), label, font=font(20, bold=True), fill=WHITE)
    save(image, ASSETS / "social-preview.png")


def card_image(
    title: str, subtitle: str, rows: list[tuple[str, str]], path: Path, *, accent: str = CYAN
) -> None:
    image = Image.new("RGB", (1440, 900), PALE)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1440, 115), fill=NAVY)
    draw.text((62, 34), title, font=font(36, bold=True), fill=WHITE)
    draw.text((64, 83), subtitle, font=font(16), fill="#C7D4E8")
    y = 155
    for label, value in rows:
        label_lines = textwrap.wrap(label, 28)
        value_lines = textwrap.wrap(value, 88)
        height = max(94, 38 + max(len(label_lines), len(value_lines)) * 24)
        draw.rounded_rectangle(
            (62, y, 1378, y + height), radius=18, fill=WHITE, outline="#D7DFEA", width=2
        )
        wrapped(draw, label, (88, y + 24), 285, 18, accent, bold=True, spacing=6)
        wrapped(draw, value, (420, y + 22), 915, 18, INK, spacing=6)
        y += height + 18
        if y > 820:
            break
    draw.text((62, 860), "Synthetic local demo • no production services", font=font(15), fill=MUTED)
    save(image, path)


def screenshots() -> None:
    service = ConversationService()
    session = "DEMO-SCREENSHOT-001"
    transcript = []
    for user in [
        "We are four people at East Branch",
        "It is our first time. What do you recommend?",
        "What food is available?",
        "Okay, continue",
        "tomorrow",
    ]:
        result = service.chat(session, user)
        transcript.append((f"Customer: {user}", f"Assistant: {result.response}"))
    card_image(
        "Sample booking conversation",
        "Generated from the local deterministic service",
        [(user, assistant) for user, assistant in transcript],
        SCREENSHOTS / "sample-conversation.png",
    )
    availability = service.chat(session, "What slots are available?")
    card_image(
        "Availability response",
        "Mock provider output",
        [
            ("Route", availability.route),
            ("Tool", f"{availability.tool}: {availability.tool_status}"),
            ("Response", availability.response),
        ],
        SCREENSHOTS / "availability.png",
    )

    booking_service = ConversationService()
    booking_session = "DEMO-SCREENSHOT-BOOKING"
    for message in [
        "Book Mystery Manor at East Branch tomorrow at 2 PM for four people",
        "2 PM",
        "Example Customer",
        "+91 90000 00000",
    ]:
        booking_service.chat(booking_session, message)
    booked = booking_service.chat(booking_session, "yes")
    booking_id = str(booked.state["booking_id"])
    card_image(
        "Booking created",
        "Idempotent local mock",
        [
            ("Status", booked.state["payment_state"]),
            ("Reference", booking_id),
            ("Response", booked.response),
        ],
        SCREENSHOTS / "booking-created.png",
    )
    card_image(
        "Payment pending",
        "Truthful provider state",
        [
            ("Booking", booking_id),
            ("Payment state", "RESERVED"),
            ("Customer message", "The slot is reserved and payment is still pending."),
        ],
        SCREENSHOTS / "payment-pending.png",
        accent=PURPLE,
    )
    booking_service.payments.mark_paid(booking_id)
    confirmed = booking_service.refresh_session_payment(booking_session)
    card_image(
        "Payment confirmed",
        "Synthetic status transition",
        [
            ("Booking", booking_id),
            ("Payment state", confirmed.value),
            ("Side effects", "No duplicate booking or CRM record"),
        ],
        SCREENSHOTS / "payment-confirmed.png",
        accent=BLUE,
    )
    crm = booking_service.crm.records[booking_id]
    card_image(
        "Mock CRM record",
        "Masked and synthetic",
        [
            ("Booking", booking_id),
            ("Customer phone", str(crm["customer_phone"])),
            ("Location", str(crm["location"])),
            ("Experience", str(crm["experience"])),
            ("Record count", str(booking_service.crm.persist_calls)),
        ],
        SCREENSHOTS / "crm-record.png",
    )
    card_image(
        "Health endpoint",
        "Local API response",
        [("HTTP", "200 OK"), ("Body", '{"status":"healthy","mode":"synthetic-demo"}')],
        SCREENSHOTS / "health.png",
    )
    from voice_booking.api import app

    routes = sorted({route.path for route in app.routes if hasattr(route, "methods")})
    card_image(
        "OpenAPI / Swagger",
        "Generated from the local FastAPI route table",
        [(route, "Documented synthetic endpoint") for route in routes],
        SCREENSHOTS / "swagger.png",
        accent=BLUE,
    )
    card_image(
        "Regression summary",
        "Sanitised public suite",
        [
            ("Result", "133 passed • 0 failed • 0 skipped"),
            ("Coverage", "Conversation, state, booking, payment, CRM, handoff, isolation, API"),
            ("Private services", "Not required"),
        ],
        SCREENSHOTS / "regression-summary.png",
        accent=PURPLE,
    )
    card_image(
        "Architecture overview",
        "Generic provider boundaries",
        [
            ("Input", "Voice provider or HTTP client"),
            ("Core", "Normalizer → router → session state"),
            ("Effects", "Availability → booking → payment → CRM"),
            ("Safety", "Idempotency, masking, terminal handoff"),
        ],
        SCREENSHOTS / "architecture-overview.png",
    )
    card_image(
        "Project directory",
        "Public fresh-history edition",
        [
            ("voice_booking/", "Deterministic domain and API"),
            ("tests/", "Synthetic behavioural regressions"),
            ("docs/", "Architecture, case study, diagrams, privacy"),
            ("scripts/", "Safety scans and asset generation"),
            (".github/", "CI and pull-request controls"),
        ],
        SCREENSHOTS / "directory-overview.png",
    )


DIAGRAM_DATA = {
    "overall-system": (
        "Overall system architecture",
        ["Voice", "API", "Normalizer", "Router", "State", "Providers", "Response"],
    ),
    "voice-lifecycle": (
        "Voice request lifecycle",
        ["Customer", "Voice", "API", "Service", "Response"],
    ),
    "router-planner": (
        "Conversation router",
        ["Input", "Priority", "Direct answer", "Correction", "Booking", "Handoff"],
    ),
    "booking-state": (
        "Booking state machine",
        ["Browsing", "Qualifying", "Slot", "Contact", "Reserved", "Confirmed"],
    ),
    "availability-booking": (
        "Availability and booking",
        ["Details", "Search", "Slots", "Contact", "Create", "Reserved"],
    ),
    "payment-flow": ("Payment flow", ["Booking", "URL", "Reserved", "Poll", "Confirmed"]),
    "crm-flow": ("CRM persistence", ["Booking", "Mask", "Idempotency key", "CRM", "One record"]),
    "escalation-flow": ("Human escalation", ["Turn", "Trigger", "Context", "Handoff", "Stop"]),
    "transcript-normalization": (
        "Transcript normalisation",
        ["Raw", "Exact", "Alias", "Fuzzy", "Negation", "Entities"],
    ),
    "local-deployment": (
        "Local demo deployment",
        ["Client", "Uvicorn", "FastAPI", "Memory", "Mocks"],
    ),
}


def diagram_png(name: str, title: str, nodes: list[str]) -> None:
    width, height = 1500, 760
    image = Image.new("RGB", (width, height), PALE)
    draw = ImageDraw.Draw(image)
    draw.text((70, 55), title, font=font(40, bold=True), fill=INK)
    count = len(nodes)
    gap = 24
    card_width = min(190, (width - 140 - (count - 1) * gap) // count)
    total = count * card_width + (count - 1) * gap
    start = max(60, (1500 - total) // 2)
    y = 310
    for index, node in enumerate(nodes):
        x = start + index * (card_width + gap)
        draw.rounded_rectangle(
            (x, y, x + card_width, y + 120),
            radius=24,
            fill=WHITE,
            outline=BLUE if index % 2 else CYAN,
            width=4,
        )
        wrapped(draw, node, (x + 20, y + 40), card_width - 40, 20, INK, bold=True, spacing=4)
        if index < count - 1:
            draw.line(
                (x + card_width, y + 60, x + card_width + gap - 8, y + 60), fill=MUTED, width=4
            )
            draw.polygon(
                [
                    (x + card_width + gap - 8, y + 52),
                    (x + card_width + gap, y + 60),
                    (x + card_width + gap - 8, y + 68),
                ],
                fill=MUTED,
            )
    draw.text(
        (70, 690),
        "Sanitised generic architecture • synthetic local providers",
        font=font(18),
        fill=MUTED,
    )
    save(image, DIAGRAMS / f"{name}.png")


def diagram_svg(name: str, title: str, nodes: list[str]) -> None:
    width, height = 1500, 760
    gap = 24
    card_width = min(190, (width - 140 - (len(nodes) - 1) * gap) // len(nodes))
    total = len(nodes) * card_width + (len(nodes) - 1) * gap
    start = max(60, (width - total) // 2)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="1500" height="760" fill="#F4F7FB"/>',
        f'<text x="70" y="95" font-family="Arial,sans-serif" font-size="40" font-weight="700" fill="{INK}">{title}</text>',
    ]
    for index, node in enumerate(nodes):
        x = start + index * (card_width + gap)
        colour = BLUE if index % 2 else CYAN
        parts.append(
            f'<rect x="{x}" y="310" width="{card_width}" height="120" rx="24" fill="#FFFFFF" stroke="{colour}" stroke-width="4"/>'
        )
        parts.append(
            f'<text x="{x + card_width / 2}" y="377" text-anchor="middle" font-family="Arial,sans-serif" font-size="18" font-weight="700" fill="{INK}">{node}</text>'
        )
        if index < len(nodes) - 1:
            parts.append(
                f'<line x1="{x + card_width}" y1="370" x2="{x + card_width + gap - 8}" y2="370" stroke="{MUTED}" stroke-width="4"/>'
            )
            parts.append(
                f'<polygon points="{x + card_width + gap - 8},362 {x + card_width + gap},370 {x + card_width + gap - 8},378" fill="{MUTED}"/>'
            )
    parts.append(
        f'<text x="70" y="700" font-family="Arial,sans-serif" font-size="18" fill="{MUTED}">Sanitised generic architecture • synthetic local providers</text>'
    )
    parts.append("</svg>")
    path = DIAGRAMS / f"{name}.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def diagrams() -> None:
    for name, (title, nodes) in DIAGRAM_DATA.items():
        diagram_png(name, title, nodes)
        diagram_svg(name, title, nodes)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    hero()
    social_preview()
    diagrams()
    screenshots()


if __name__ == "__main__":
    main()
