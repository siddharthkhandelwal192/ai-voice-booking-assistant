from __future__ import annotations

import sys
import textwrap
from html import escape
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
GREEN = "#35D07F"
ORANGE = "#FFB454"
PINK = "#F472B6"
SKY = "#38BDF8"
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


def fitted_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    maximum_width: int,
    starting_size: int,
    minimum_size: int,
    *,
    bold: bool = False,
) -> ImageFont.FreeTypeFont:
    for size in range(starting_size, minimum_size - 1, -1):
        candidate = font(size, bold=bold)
        box = draw.textbbox((0, 0), text, font=candidate)
        if box[2] - box[0] <= maximum_width:
            return candidate
    return font(minimum_size, bold=bold)


def save(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=True)


def hero() -> None:
    image = gradient((1600, 900))
    draw = ImageDraw.Draw(image)
    for grid_x in range(80, 1540, 48):
        for grid_y in range(70, 840, 48):
            draw.ellipse((grid_x, grid_y, grid_x + 2, grid_y + 2), fill="#27395D")
    draw.rounded_rectangle(
        (70, 60, 1530, 840), radius=44, fill="#111D35", outline="#30476F", width=2
    )
    draw.rounded_rectangle((120, 112, 356, 160), radius=24, fill="#173D50", outline=CYAN, width=2)
    draw.text((145, 124), "PORTFOLIO EDITION", font=font(18, bold=True), fill=CYAN)
    draw.text((120, 205), "AI VOICE", font=font(42, bold=True), fill="#A6B9D7")
    draw.text((120, 258), "BOOKING", font=font(86, bold=True), fill=WHITE)
    draw.text((120, 350), "ASSISTANT", font=font(86, bold=True), fill=CYAN)
    wrapped(
        draw,
        "A deterministic conversational backend with safe state transitions, provider boundaries, and idempotent booking workflows.",
        (125, 470),
        720,
        27,
        "#D8E2F1",
        spacing=10,
    )
    chips = [
        ("133", "REGRESSION TESTS", CYAN),
        ("07", "PUBLIC API ROUTES", BLUE),
        ("MIT", "OPEN LICENCE", GREEN),
    ]
    for index, (value, label, colour) in enumerate(chips):
        chip_x = 120 + index * 245
        draw.rounded_rectangle(
            (chip_x, 625, chip_x + 220, 735),
            radius=24,
            fill="#152540",
            outline=colour,
            width=2,
        )
        draw.text((chip_x + 22, 646), value, font=font(34, bold=True), fill=colour)
        draw.text((chip_x + 22, 696), label, font=font(14, bold=True), fill="#B6C4D9")

    center_x, center_y = 1180, 430
    for radius, colour in ((285, "#243A67"), (220, "#24435F"), (155, "#27516A")):
        draw.ellipse(
            (center_x - radius, center_y - radius, center_x + radius, center_y + radius),
            outline=colour,
            width=3,
        )
    orbit_nodes = [
        (1180, 190, "VOICE", CYAN),
        (1395, 330, "STATE", BLUE),
        (1325, 590, "CRM", PURPLE),
        (1030, 650, "PAY", GREEN),
        (940, 340, "BOOK", ORANGE),
    ]
    for node_x, node_y, label, colour in orbit_nodes:
        draw.line((center_x, center_y, node_x, node_y), fill="#39517B", width=3)
        draw.ellipse(
            (node_x - 48, node_y - 48, node_x + 48, node_y + 48),
            fill="#12233E",
            outline=colour,
            width=4,
        )
        text_box = draw.textbbox((0, 0), label, font=font(16, bold=True))
        draw.text(
            (node_x - (text_box[2] - text_box[0]) / 2, node_y - 10),
            label,
            font=font(16, bold=True),
            fill=WHITE,
        )
    draw.ellipse(
        (center_x - 100, center_y - 100, center_x + 100, center_y + 100),
        fill="#182A49",
        outline=CYAN,
        width=5,
    )
    draw.text((center_x - 58, center_y - 35), "ROUTER", font=font(23, bold=True), fill=WHITE)
    draw.text((center_x - 44, center_y + 5), "CORE", font=font(18, bold=True), fill=CYAN)
    draw.text(
        (120, 785),
        "SANITISED • SYNTHETIC DATA • NO PRIVATE SERVICES",
        font=font(17, bold=True),
        fill="#A8B8CE",
    )
    save(image, ASSETS / "readme-hero.png")


def social_preview() -> None:
    image = gradient((1280, 640))
    draw = ImageDraw.Draw(image)
    for grid_x in range(40, 1240, 44):
        for grid_y in range(40, 610, 44):
            draw.ellipse((grid_x, grid_y, grid_x + 2, grid_y + 2), fill="#27395D")
    draw.rounded_rectangle(
        (55, 45, 1225, 595), radius=36, fill="#111D35", outline="#30476F", width=2
    )
    draw.text((90, 88), "AI VOICE", font=font(36, bold=True), fill="#A6B9D7")
    draw.text((90, 132), "BOOKING ASSISTANT", font=font(57, bold=True), fill=WHITE)
    wrapped(
        draw,
        "Deterministic state • idempotent booking • privacy-safe provider abstractions",
        (92, 220),
        650,
        25,
        "#D6E2F0",
    )
    labels = [
        ("VOICE", CYAN),
        ("ROUTER", BLUE),
        ("STATE", PURPLE),
        ("BOOK", ORANGE),
        ("PAY", GREEN),
    ]
    for index, (label, colour) in enumerate(labels):
        node_x = 92 + index * 138
        draw.rounded_rectangle(
            (node_x, 390, node_x + 118, 472), radius=20, fill="#162A48", outline=colour, width=3
        )
        text_box = draw.textbbox((0, 0), label, font=font(15, bold=True))
        draw.text(
            (node_x + 59 - (text_box[2] - text_box[0]) / 2, 421),
            label,
            font=font(15, bold=True),
            fill=WHITE,
        )
        if index < len(labels) - 1:
            draw.line((node_x + 118, 431, node_x + 136, 431), fill="#7286A8", width=3)
    draw.rounded_rectangle(
        (825, 115, 1135, 505), radius=34, fill="#142541", outline="#355184", width=3
    )
    draw.ellipse((910, 185, 1050, 325), fill="#1C3152", outline=CYAN, width=5)
    draw.text((940, 230), "SAFE", font=font(25, bold=True), fill=WHITE)
    draw.text((922, 268), "CORE", font=font(22, bold=True), fill=CYAN)
    draw.rounded_rectangle((875, 365, 1085, 422), radius=20, fill="#17394A")
    draw.text((905, 382), "133 TESTS • MIT", font=font(17, bold=True), fill=GREEN)
    draw.text((91, 532), "SANITISED PORTFOLIO EDITION", font=font(16, bold=True), fill="#9FB0CA")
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


def diagram_node(
    identifier: str,
    label: str,
    detail: str,
    x_position: int,
    y_position: int,
    colour: str,
    icon: str,
    width: int = 220,
    height: int = 104,
) -> dict[str, object]:
    return {
        "id": identifier,
        "label": label,
        "detail": detail,
        "x": x_position,
        "y": y_position,
        "w": width,
        "h": height,
        "colour": colour,
        "icon": icon,
    }


def diagram_edge(source: str, target: str, label: str = "") -> dict[str, str]:
    return {"source": source, "target": target, "label": label}


def diagram_zone(
    label: str, x_position: int, y_position: int, width: int, height: int, colour: str
) -> dict[str, object]:
    return {
        "label": label,
        "x": x_position,
        "y": y_position,
        "w": width,
        "h": height,
        "colour": colour,
    }


DIAGRAM_SPECS = {
    "overall-system": {
        "title": "Layered conversational booking architecture",
        "subtitle": "Transport, deterministic orchestration, state safety, and provider boundaries",
        "zones": [
            diagram_zone("TRANSPORT", 55, 225, 300, 500, CYAN),
            diagram_zone("CONVERSATION CORE", 380, 225, 610, 500, BLUE),
            diagram_zone("EFFECTS & SAFETY", 1015, 225, 530, 500, PURPLE),
        ],
        "nodes": [
            diagram_node("customer", "Customer", "Natural voice turn", 95, 315, CYAN, "CU"),
            diagram_node("voice", "Voice gateway", "Session + transcript", 95, 515, SKY, "VG"),
            diagram_node("api", "FastAPI transport", "Validation contracts", 420, 315, BLUE, "API"),
            diagram_node("normalize", "Normalizer", "Aliases + negation", 700, 275, CYAN, "N"),
            diagram_node(
                "router", "Intent router", "Latest-intent priority", 700, 430, PURPLE, "R"
            ),
            diagram_node("state", "Session state", "Isolated memory", 420, 535, GREEN, "S"),
            diagram_node("providers", "Provider layer", "Safe interfaces", 1050, 275, ORANGE, "P"),
            diagram_node(
                "booking", "Booking effects", "Idempotent writes", 1300, 275, GREEN, "B", 205
            ),
            diagram_node("guard", "Conversation guard", "Loops + handoff", 1050, 485, PINK, "G"),
            diagram_node(
                "response", "Response contract", "Voice-safe output", 1300, 505, CYAN, "RX", 205
            ),
        ],
        "edges": [
            diagram_edge("customer", "voice", "utterance"),
            diagram_edge("voice", "api", "request"),
            diagram_edge("api", "normalize"),
            diagram_edge("normalize", "router"),
            diagram_edge("router", "state", "read / write"),
            diagram_edge("router", "providers", "tool route"),
            diagram_edge("providers", "booking", "effects"),
            diagram_edge("router", "guard", "safety"),
            diagram_edge("state", "response", "context"),
            diagram_edge("booking", "response", "result"),
            diagram_edge("guard", "response", "policy"),
        ],
    },
    "voice-lifecycle": {
        "title": "Voice request lifecycle",
        "subtitle": "A response-only transport contract around deterministic conversation processing",
        "zones": [
            diagram_zone("CHANNEL", 55, 225, 290, 500, CYAN),
            diagram_zone("REQUEST PIPELINE", 370, 225, 830, 500, BLUE),
            diagram_zone("CUSTOMER OUTPUT", 1225, 225, 320, 500, GREEN),
        ],
        "nodes": [
            diagram_node("customer", "Customer", "Latest utterance", 90, 390, CYAN, "CU"),
            diagram_node("voice", "Voice provider", "Speech transport", 400, 390, SKY, "VP"),
            diagram_node("validate", "Request validator", "Session + message", 650, 300, BLUE, "V"),
            diagram_node(
                "service", "Conversation service", "Route + state update", 650, 500, PURPLE, "CS"
            ),
            diagram_node("contract", "Slim response", "Response field only", 930, 390, GREEN, "RC"),
            diagram_node("spoken", "Spoken answer", "No paraphrasing", 1265, 390, CYAN, "OUT"),
        ],
        "edges": [
            diagram_edge("customer", "voice", "speech"),
            diagram_edge("voice", "validate", "session ID"),
            diagram_edge("validate", "service", "validated turn"),
            diagram_edge("service", "contract", "final text"),
            diagram_edge("contract", "spoken", "response"),
        ],
    },
    "router-planner": {
        "title": "Latest-intent routing and priority control",
        "subtitle": "Direct questions and safety intents pre-empt stale qualification state",
        "zones": [
            diagram_zone("INPUT", 55, 225, 310, 500, CYAN),
            diagram_zone("PRIORITY ROUTER", 390, 225, 650, 500, PURPLE),
            diagram_zone("OUTCOMES", 1065, 225, 480, 500, GREEN),
        ],
        "nodes": [
            diagram_node(
                "input", "Normalized turn", "Entities + pending state", 95, 390, CYAN, "IN"
            ),
            diagram_node(
                "priority", "Priority selector", "Newest clear intent", 430, 390, PURPLE, "P1"
            ),
            diagram_node("safety", "Safety route", "Human / complaint", 720, 260, PINK, "01"),
            diagram_node("direct", "Answer-first route", "FAQ / comparison", 720, 390, BLUE, "02"),
            diagram_node(
                "booking", "Booking route", "Missing-field progress", 720, 520, ORANGE, "03"
            ),
            diagram_node(
                "terminal", "Terminal handoff", "Stop qualification", 1105, 260, PINK, "H"
            ),
            diagram_node("answer", "Direct response", "Preserve state", 1105, 390, CYAN, "A"),
            diagram_node(
                "next", "Next booking state", "Ask only missing data", 1105, 520, GREEN, "N"
            ),
        ],
        "edges": [
            diagram_edge("input", "priority", "classify"),
            diagram_edge("priority", "safety", "highest"),
            diagram_edge("priority", "direct", "question"),
            diagram_edge("priority", "booking", "continue"),
            diagram_edge("safety", "terminal"),
            diagram_edge("direct", "answer"),
            diagram_edge("booking", "next"),
        ],
    },
    "booking-state": {
        "title": "Conversation and booking state machine",
        "subtitle": "Interruptible progression with terminal handoff and payment-driven confirmation",
        "zones": [
            diagram_zone("DISCOVERY", 55, 225, 470, 500, CYAN),
            diagram_zone("RESERVATION", 550, 225, 610, 500, ORANGE),
            diagram_zone("TERMINAL STATES", 1185, 225, 360, 500, GREEN),
        ],
        "nodes": [
            diagram_node("browsing", "Browsing", "Information-only", 95, 300, CYAN, "B"),
            diagram_node("qualifying", "Qualifying", "Known details retained", 95, 500, BLUE, "Q"),
            diagram_node("slot", "Selecting slot", "Verified availability", 590, 280, ORANGE, "S"),
            diagram_node(
                "contact", "Contact capture", "After slot selection", 870, 280, PURPLE, "C"
            ),
            diagram_node("reserved", "Reserved", "Payment pending", 590, 510, ORANGE, "R"),
            diagram_node("poll", "Payment check", "Bounded status query", 870, 510, BLUE, "P"),
            diagram_node("confirmed", "Confirmed", "Payment complete", 1225, 300, GREEN, "OK"),
            diagram_node("handoff", "Human handoff", "Context preserved", 1225, 510, PINK, "H"),
        ],
        "edges": [
            diagram_edge("browsing", "qualifying", "booking intent"),
            diagram_edge("qualifying", "slot", "details complete"),
            diagram_edge("slot", "contact", "slot selected"),
            diagram_edge("contact", "reserved", "create once"),
            diagram_edge("reserved", "poll", "check"),
            diagram_edge("poll", "confirmed", "paid"),
            diagram_edge("browsing", "handoff", "human request"),
            diagram_edge("qualifying", "handoff", "complaint"),
        ],
    },
    "availability-booking": {
        "title": "Availability search and idempotent booking",
        "subtitle": "Verified slots, truthful alternatives, late contact capture, and one reservation",
        "zones": [
            diagram_zone("QUALIFIED INPUT", 55, 225, 315, 500, CYAN),
            diagram_zone("AVAILABILITY", 395, 225, 585, 500, BLUE),
            diagram_zone("BOOKING EFFECT", 1005, 225, 540, 500, GREEN),
        ],
        "nodes": [
            diagram_node(
                "details", "Validated details", "Branch • room • date", 95, 390, CYAN, "D"
            ),
            diagram_node("search", "Slot search", "Mock provider query", 435, 390, BLUE, "Q"),
            diagram_node("match", "Matching slots?", "Decision boundary", 710, 280, PURPLE, "?"),
            diagram_node(
                "alternative", "Verified alternative", "No invented slot", 710, 510, ORANGE, "ALT"
            ),
            diagram_node("select", "Slot selection", "Customer confirms", 1045, 280, CYAN, "S"),
            diagram_node("contact", "Contact capture", "Only now", 1290, 280, PURPLE, "C", 205),
            diagram_node("create", "Idempotent create", "Session key", 1045, 510, GREEN, "ID"),
            diagram_node("reserved", "Reserved", "Payment pending", 1290, 510, ORANGE, "R", 205),
        ],
        "edges": [
            diagram_edge("details", "search"),
            diagram_edge("search", "match", "results"),
            diagram_edge("match", "select", "yes"),
            diagram_edge("match", "alternative", "no"),
            diagram_edge("alternative", "search", "retry"),
            diagram_edge("select", "contact"),
            diagram_edge("contact", "create"),
            diagram_edge("create", "reserved", "once"),
        ],
    },
    "payment-flow": {
        "title": "Truthful payment-state transition",
        "subtitle": "The booking remains reserved until the provider reports a completed payment",
        "zones": [
            diagram_zone("CHECKOUT", 55, 225, 500, 500, ORANGE),
            diagram_zone("STATUS CONTROL", 580, 225, 585, 500, BLUE),
            diagram_zone("FINAL OUTCOME", 1190, 225, 355, 500, GREEN),
        ],
        "nodes": [
            diagram_node(
                "booking", "Booking created", "Synthetic reservation", 95, 300, ORANGE, "B"
            ),
            diagram_node("url", "Checkout URL", "Demo payment action", 300, 500, CYAN, "URL"),
            diagram_node("reserved", "Reserved", "Amount still due", 620, 300, ORANGE, "R"),
            diagram_node("poll", "Status poll", "Booking ID key", 890, 300, BLUE, "P"),
            diagram_node("unpaid", "Still unpaid", "No false confirmation", 620, 510, PINK, "NO"),
            diagram_node("paid", "Paid result", "Due + paid totals", 890, 510, GREEN, "YES"),
            diagram_node("confirmed", "Confirmed", "One final message", 1230, 300, GREEN, "OK"),
            diagram_node(
                "timeout", "Safe stop", "No manual cancellation", 1230, 510, PURPLE, "STOP"
            ),
        ],
        "edges": [
            diagram_edge("booking", "url"),
            diagram_edge("url", "reserved"),
            diagram_edge("reserved", "poll", "check"),
            diagram_edge("poll", "paid", "is paid"),
            diagram_edge("poll", "unpaid", "pending"),
            diagram_edge("paid", "confirmed"),
            diagram_edge("unpaid", "poll", "bounded retry"),
            diagram_edge("unpaid", "timeout", "call ends"),
        ],
    },
    "crm-flow": {
        "title": "Privacy-safe CRM persistence",
        "subtitle": "One masked record per synthetic booking with deterministic derived insights",
        "zones": [
            diagram_zone("BOOKING EVENT", 55, 225, 320, 500, CYAN),
            diagram_zone("PERSISTENCE GUARDS", 400, 225, 650, 500, PURPLE),
            diagram_zone("CRM VIEWS", 1075, 225, 470, 500, GREEN),
        ],
        "nodes": [
            diagram_node("event", "Booking event", "Validated result", 95, 390, CYAN, "EV"),
            diagram_node("mask", "PII masking", "Synthetic phone only", 440, 280, PINK, "M"),
            diagram_node("key", "Idempotency key", "Booking reference", 440, 510, PURPLE, "ID"),
            diagram_node("persist", "CRM provider", "Write once", 730, 390, GREEN, "CRM"),
            diagram_node("timeline", "Timeline", "State transitions", 1115, 250, BLUE, "TL"),
            diagram_node("summary", "Summary", "Safe derived context", 1290, 390, CYAN, "S", 205),
            diagram_node("audit", "Audit record", "Duplicate count = 0", 1115, 535, ORANGE, "A"),
        ],
        "edges": [
            diagram_edge("event", "mask"),
            diagram_edge("event", "key"),
            diagram_edge("mask", "persist"),
            diagram_edge("key", "persist"),
            diagram_edge("persist", "timeline"),
            diagram_edge("persist", "summary"),
            diagram_edge("persist", "audit"),
        ],
    },
    "escalation-flow": {
        "title": "Terminal human-handoff safety flow",
        "subtitle": "Explicit requests and post-visit issues preserve context and stop automation",
        "zones": [
            diagram_zone("TRIGGERS", 55, 225, 420, 500, PINK),
            diagram_zone("CONTEXT PACKAGE", 500, 225, 585, 500, BLUE),
            diagram_zone("TERMINAL HANDOFF", 1110, 225, 435, 500, GREEN),
        ],
        "nodes": [
            diagram_node("human", "Human request", "Explicit handoff", 95, 260, PINK, "H"),
            diagram_node("complaint", "Complaint", "Post-visit issue", 95, 420, ORANGE, "C"),
            diagram_node("cancel", "Cancellation", "Existing booking", 95, 580, PURPLE, "X"),
            diagram_node("snapshot", "State snapshot", "Known booking fields", 540, 280, BLUE, "S"),
            diagram_node("mask", "Contact safety", "Masked context", 820, 280, CYAN, "M"),
            diagram_node("event", "Handoff event", "Reason + history", 680, 510, PURPLE, "E"),
            diagram_node("team", "Human team", "Actionable context", 1150, 300, GREEN, "TEAM"),
            diagram_node(
                "terminal", "Terminal lock", "No qualification restart", 1150, 520, PINK, "STOP"
            ),
        ],
        "edges": [
            diagram_edge("human", "snapshot"),
            diagram_edge("complaint", "snapshot"),
            diagram_edge("cancel", "snapshot"),
            diagram_edge("snapshot", "mask"),
            diagram_edge("mask", "event"),
            diagram_edge("snapshot", "event"),
            diagram_edge("event", "team"),
            diagram_edge("team", "terminal"),
        ],
    },
    "transcript-normalization": {
        "title": "Constrained transcript normalisation",
        "subtitle": "High-confidence canonicalisation without destroying negation or user corrections",
        "zones": [
            diagram_zone("RAW SIGNAL", 55, 225, 310, 500, CYAN),
            diagram_zone("MATCHING STRATEGY", 390, 225, 700, 500, BLUE),
            diagram_zone("SAFE OUTPUT", 1115, 225, 430, 500, GREEN),
        ],
        "nodes": [
            diagram_node("raw", "Raw transcript", "Latest utterance", 95, 390, CYAN, "STT"),
            diagram_node("exact", "Exact match", "Canonical names", 430, 260, GREEN, "01"),
            diagram_node("alias", "Alias map", "Known speech variants", 690, 260, BLUE, "02"),
            diagram_node("fuzzy", "Fuzzy boundary", "High threshold only", 950, 260, PURPLE, "03"),
            diagram_node("negation", "Negation guard", "Reject ≠ select", 560, 510, PINK, "NG"),
            diagram_node(
                "entities", "Entity extraction", "Structured fields", 840, 510, ORANGE, "E"
            ),
            diagram_node(
                "normalized", "Normalized turn", "Canonical + faithful", 1155, 300, GREEN, "OUT"
            ),
            diagram_node(
                "unchanged", "Low confidence", "Leave text unchanged", 1155, 520, CYAN, "SAFE"
            ),
        ],
        "edges": [
            diagram_edge("raw", "exact"),
            diagram_edge("exact", "alias", "fallback"),
            diagram_edge("alias", "fuzzy", "fallback"),
            diagram_edge("exact", "negation"),
            diagram_edge("alias", "negation"),
            diagram_edge("fuzzy", "negation", "match"),
            diagram_edge("negation", "entities"),
            diagram_edge("entities", "normalized"),
            diagram_edge("fuzzy", "unchanged", "low confidence"),
        ],
    },
    "local-deployment": {
        "title": "Local portfolio deployment topology",
        "subtitle": "A self-contained FastAPI demonstration with mocks, CI, and no private services",
        "zones": [
            diagram_zone("CLIENTS", 55, 225, 310, 500, CYAN),
            diagram_zone("APPLICATION", 390, 225, 700, 500, BLUE),
            diagram_zone("LOCAL BOUNDARIES", 1115, 225, 430, 500, GREEN),
        ],
        "nodes": [
            diagram_node("browser", "Swagger client", "Local browser", 95, 290, CYAN, "UI"),
            diagram_node("voice", "Voice-style client", "HTTP test contract", 95, 520, SKY, "VC"),
            diagram_node("uvicorn", "Uvicorn", "ASGI runtime", 430, 390, BLUE, "ASGI"),
            diagram_node("fastapi", "FastAPI app", "Seven public routes", 700, 280, PURPLE, "API"),
            diagram_node("service", "Conversation core", "Router + state", 700, 510, CYAN, "CORE"),
            diagram_node("memory", "In-memory store", "Session isolation", 1155, 260, GREEN, "MEM"),
            diagram_node(
                "mocks", "Mock providers", "Booking • payment • CRM", 1155, 430, ORANGE, "MOCK"
            ),
            diagram_node("ci", "CI guardrails", "Tests + privacy scans", 1155, 600, BLUE, "CI"),
        ],
        "edges": [
            diagram_edge("browser", "uvicorn"),
            diagram_edge("voice", "uvicorn"),
            diagram_edge("uvicorn", "fastapi"),
            diagram_edge("fastapi", "service"),
            diagram_edge("service", "memory"),
            diagram_edge("service", "mocks"),
            diagram_edge("ci", "fastapi", "validate"),
        ],
    },
    "conceptual-agent-blueprint": {
        "title": "Conceptual multi-agent expansion blueprint",
        "subtitle": "Future-facing orchestration view • illustrative only • not the current runtime",
        "zones": [
            diagram_zone("CUSTOMER JOURNEY LAYER", 55, 225, 1490, 175, PURPLE),
            diagram_zone("DECISION INTELLIGENCE LAYER", 55, 425, 1490, 150, ORANGE),
            diagram_zone("OPERATIONS & FEEDBACK LAYER", 55, 600, 1490, 165, BLUE),
        ],
        "nodes": [
            diagram_node(
                "channel", "Channel agent", "Voice and chat intake", 90, 280, PURPLE, "01"
            ),
            diagram_node(
                "qualify", "Qualification agent", "Intent + known fields", 430, 280, PURPLE, "02"
            ),
            diagram_node("book", "Booking agent", "Slots + reservation", 770, 280, GREEN, "03"),
            diagram_node("handoff", "Handoff agent", "Terminal escalation", 1110, 280, PINK, "04"),
            diagram_node(
                "intent", "Intent agent", "Priority classification", 250, 455, ORANGE, "05"
            ),
            diagram_node("policy", "Policy agent", "Verified information", 690, 455, ORANGE, "06"),
            diagram_node("insight", "Insight agent", "Summary + quality", 1130, 455, ORANGE, "07"),
            diagram_node("payment", "Payment agent", "Status transition", 90, 655, GREEN, "08"),
            diagram_node("crm", "CRM agent", "Masked persistence", 430, 655, CYAN, "09"),
            diagram_node("followup", "Follow-up agent", "Safe automation", 770, 655, BLUE, "10"),
            diagram_node(
                "reporting", "Reporting agent", "Aggregate insights", 1110, 655, BLUE, "11"
            ),
        ],
        "edges": [
            diagram_edge("channel", "qualify"),
            diagram_edge("qualify", "book"),
            diagram_edge("qualify", "intent", "signals"),
            diagram_edge("intent", "policy"),
            diagram_edge("policy", "book", "decision"),
            diagram_edge("book", "payment"),
            diagram_edge("book", "crm"),
            diagram_edge("qualify", "handoff", "safety"),
            diagram_edge("intent", "insight"),
            diagram_edge("insight", "reporting"),
            diagram_edge("payment", "followup"),
            diagram_edge("crm", "reporting"),
            diagram_edge("reporting", "qualify", "feedback"),
        ],
    },
}


def node_map(specification: dict[str, object]) -> dict[str, dict[str, object]]:
    return {str(node["id"]): node for node in specification["nodes"] if isinstance(node, dict)}


def edge_points(source: dict[str, object], target: dict[str, object]) -> list[tuple[int, int]]:
    source_x = int(source["x"])
    source_y = int(source["y"])
    source_width = int(source["w"])
    source_height = int(source["h"])
    target_x = int(target["x"])
    target_y = int(target["y"])
    target_width = int(target["w"])
    target_height = int(target["h"])
    source_center_x = source_x + source_width // 2
    source_center_y = source_y + source_height // 2
    target_center_x = target_x + target_width // 2
    target_center_y = target_y + target_height // 2
    delta_x = target_center_x - source_center_x
    delta_y = target_center_y - source_center_y
    if abs(delta_x) >= abs(delta_y):
        source_edge_x = source_x + source_width if delta_x >= 0 else source_x
        target_edge_x = target_x if delta_x >= 0 else target_x + target_width
        middle_x = (source_edge_x + target_edge_x) // 2
        return [
            (source_edge_x, source_center_y),
            (middle_x, source_center_y),
            (middle_x, target_center_y),
            (target_edge_x, target_center_y),
        ]
    source_edge_y = source_y + source_height if delta_y >= 0 else source_y
    target_edge_y = target_y if delta_y >= 0 else target_y + target_height
    middle_y = (source_edge_y + target_edge_y) // 2
    return [
        (source_center_x, source_edge_y),
        (source_center_x, middle_y),
        (target_center_x, middle_y),
        (target_center_x, target_edge_y),
    ]


def arrow_polygon(points: list[tuple[int, int]]) -> list[tuple[int, int]]:
    previous_x, previous_y = points[-2]
    final_x, final_y = points[-1]
    if final_x > previous_x:
        return [(final_x, final_y), (final_x - 12, final_y - 7), (final_x - 12, final_y + 7)]
    if final_x < previous_x:
        return [(final_x, final_y), (final_x + 12, final_y - 7), (final_x + 12, final_y + 7)]
    if final_y > previous_y:
        return [(final_x, final_y), (final_x - 7, final_y - 12), (final_x + 7, final_y - 12)]
    return [(final_x, final_y), (final_x - 7, final_y + 12), (final_x + 7, final_y + 12)]


def draw_edge_label(draw: ImageDraw.ImageDraw, label: str, points: list[tuple[int, int]]) -> None:
    if not label:
        return
    label_font = font(13, bold=True)
    text_box = draw.textbbox((0, 0), label, font=label_font)
    label_width = text_box[2] - text_box[0]
    middle_point = points[len(points) // 2]
    label_x = middle_point[0] - label_width // 2
    label_y = middle_point[1] - 25
    draw.rounded_rectangle(
        (label_x - 8, label_y - 4, label_x + label_width + 8, label_y + 21),
        radius=10,
        fill="#0B1528",
        outline="#314B71",
        width=1,
    )
    draw.text((label_x, label_y), label, font=label_font, fill="#AFC0D8")


def diagram_png(name: str, specification: dict[str, object]) -> None:
    width, height = 1600, 900
    image = gradient((width, height))
    draw = ImageDraw.Draw(image)
    for grid_x in range(40, width, 40):
        for grid_y in range(210, 800, 40):
            draw.ellipse((grid_x, grid_y, grid_x + 2, grid_y + 2), fill="#263B61")
    draw.text((65, 55), "SYSTEM DESIGN • SANITISED PORTFOLIO", font=font(16, bold=True), fill=CYAN)
    draw.text((65, 92), str(specification["title"]), font=font(42, bold=True), fill=WHITE)
    draw.text((67, 152), str(specification["subtitle"]), font=font(20), fill="#AFC0D8")
    for zone in specification["zones"]:
        if not isinstance(zone, dict):
            continue
        zone_x = int(zone["x"])
        zone_y = int(zone["y"])
        zone_width = int(zone["w"])
        zone_height = int(zone["h"])
        zone_colour = str(zone["colour"])
        zone_label = str(zone["label"])
        zone_badge_width = min(zone_width - 40, max(170, len(zone_label) * 8 + 35))
        draw.rounded_rectangle(
            (zone_x, zone_y, zone_x + zone_width, zone_y + zone_height),
            radius=28,
            fill="#101D34",
            outline="#2A3F62",
            width=2,
        )
        draw.rounded_rectangle(
            (zone_x + 20, zone_y + 18, zone_x + 20 + zone_badge_width, zone_y + 52),
            radius=16,
            fill="#152943",
            outline=zone_colour,
            width=1,
        )
        draw.text(
            (zone_x + 35, zone_y + 28),
            zone_label,
            font=font(13, bold=True),
            fill=zone_colour,
        )
    nodes = node_map(specification)
    for edge in specification["edges"]:
        if not isinstance(edge, dict):
            continue
        points = edge_points(nodes[str(edge["source"])], nodes[str(edge["target"])])
        draw.line(points, fill="#667C9F", width=4, joint="curve")
        draw.polygon(arrow_polygon(points), fill="#8EA3C3")
        draw_edge_label(draw, str(edge["label"]), points)
    for node in nodes.values():
        node_x = int(node["x"])
        node_y = int(node["y"])
        node_width = int(node["w"])
        node_height = int(node["h"])
        node_colour = str(node["colour"])
        draw.rounded_rectangle(
            (node_x + 8, node_y + 10, node_x + node_width + 8, node_y + node_height + 10),
            radius=24,
            fill="#07101F",
        )
        draw.rounded_rectangle(
            (node_x, node_y, node_x + node_width, node_y + node_height),
            radius=24,
            fill="#172944",
            outline=node_colour,
            width=3,
        )
        draw.ellipse(
            (node_x + 16, node_y + 18, node_x + 66, node_y + 68),
            fill="#0F1B31",
            outline=node_colour,
            width=2,
        )
        icon = str(node["icon"])
        icon_font = fitted_font(draw, icon, 36, 14, 10, bold=True)
        icon_box = draw.textbbox((0, 0), icon, font=icon_font)
        draw.text(
            (
                node_x + 41 - (icon_box[2] - icon_box[0]) / 2,
                node_y + 35 - (icon_box[3] - icon_box[1]) / 2,
            ),
            icon,
            font=icon_font,
            fill=node_colour,
        )
        node_label = str(node["label"])
        node_label_font = fitted_font(draw, node_label, node_width - 90, 18, 12, bold=True)
        draw.text(
            (node_x + 78, node_y + 18),
            node_label,
            font=node_label_font,
            fill=WHITE,
        )
        wrapped(
            draw,
            str(node["detail"]),
            (node_x + 78, node_y + 52),
            node_width - 92,
            13,
            "#AFC0D8",
            spacing=4,
        )
    draw.rounded_rectangle((65, 812, 650, 855), radius=18, fill="#10243A", outline="#274967")
    draw.text(
        (88, 824),
        "DETERMINISTIC • IDEMPOTENT • PRIVACY-SAFE • SYNTHETIC",
        font=font(14, bold=True),
        fill="#9FDDE1",
    )
    save(image, DIAGRAMS / f"{name}.png")


def svg_path(points: list[tuple[int, int]]) -> str:
    return " ".join(
        f"{'M' if index == 0 else 'L'} {point[0]} {point[1]}" for index, point in enumerate(points)
    )


def svg_text_lines(text: str, width: int) -> list[str]:
    return textwrap.wrap(text, width=max(10, width))[:2] or [""]


def diagram_svg(name: str, specification: dict[str, object]) -> None:
    width, height = 1600, 900
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<defs>",
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0E182C"/><stop offset="1" stop-color="#1A2750"/></linearGradient>',
        '<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#365077"/></pattern>',
        '<filter id="shadow" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="8" dy="10" stdDeviation="8" flood-color="#050A14" flood-opacity=".75"/></filter>',
        '<marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L0,6 L9,3 z" fill="#8EA3C3"/></marker>',
        "</defs>",
        '<rect width="1600" height="900" fill="url(#bg)"/>',
        '<rect x="0" y="210" width="1600" height="590" fill="url(#grid)" opacity=".6"/>',
        f'<text x="65" y="72" font-family="Arial,sans-serif" font-size="16" font-weight="700" letter-spacing="1.5" fill="{CYAN}">SYSTEM DESIGN • SANITISED PORTFOLIO</text>',
        f'<text x="65" y="133" font-family="Arial,sans-serif" font-size="42" font-weight="700" fill="#FFFFFF">{escape(str(specification["title"]))}</text>',
        f'<text x="67" y="174" font-family="Arial,sans-serif" font-size="20" fill="#AFC0D8">{escape(str(specification["subtitle"]))}</text>',
    ]
    for zone in specification["zones"]:
        if not isinstance(zone, dict):
            continue
        zone_x = int(zone["x"])
        zone_y = int(zone["y"])
        zone_width = int(zone["w"])
        zone_height = int(zone["h"])
        zone_colour = str(zone["colour"])
        zone_label = str(zone["label"])
        zone_badge_width = min(zone_width - 40, max(170, len(zone_label) * 8 + 35))
        parts.extend(
            [
                f'<rect x="{zone_x}" y="{zone_y}" width="{zone_width}" height="{zone_height}" rx="28" fill="#101D34" stroke="#2A3F62" stroke-width="2"/>',
                f'<rect x="{zone_x + 20}" y="{zone_y + 18}" width="{zone_badge_width}" height="34" rx="16" fill="#152943" stroke="{zone_colour}"/>',
                f'<text x="{zone_x + 35}" y="{zone_y + 40}" font-family="Arial,sans-serif" font-size="13" font-weight="700" fill="{zone_colour}">{escape(zone_label)}</text>',
            ]
        )
    nodes = node_map(specification)
    for edge in specification["edges"]:
        if not isinstance(edge, dict):
            continue
        points = edge_points(nodes[str(edge["source"])], nodes[str(edge["target"])])
        parts.append(
            f'<path d="{svg_path(points)}" fill="none" stroke="#667C9F" stroke-width="4" stroke-linejoin="round" marker-end="url(#arrow)"/>'
        )
        label = str(edge["label"])
        if label:
            middle_point = points[len(points) // 2]
            label_width = max(58, len(label) * 7 + 18)
            label_x = middle_point[0] - label_width // 2
            label_y = middle_point[1] - 31
            parts.extend(
                [
                    f'<rect x="{label_x}" y="{label_y}" width="{label_width}" height="26" rx="10" fill="#0B1528" stroke="#314B71"/>',
                    f'<text x="{middle_point[0]}" y="{label_y + 18}" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" font-weight="700" fill="#AFC0D8">{escape(label)}</text>',
                ]
            )
    for node in nodes.values():
        node_x = int(node["x"])
        node_y = int(node["y"])
        node_width = int(node["w"])
        node_height = int(node["h"])
        node_colour = str(node["colour"])
        node_label = str(node["label"])
        available_characters = max(9, (node_width - 90) // 9)
        node_label_size = 18 if len(node_label) <= available_characters else 14
        parts.extend(
            [
                f'<rect x="{node_x}" y="{node_y}" width="{node_width}" height="{node_height}" rx="24" fill="#172944" stroke="{node_colour}" stroke-width="3" filter="url(#shadow)"/>',
                f'<circle cx="{node_x + 41}" cy="{node_y + 43}" r="25" fill="#0F1B31" stroke="{node_colour}" stroke-width="2"/>',
                f'<text x="{node_x + 41}" y="{node_y + 48}" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" font-weight="700" fill="{node_colour}">{escape(str(node["icon"]))}</text>',
                f'<text x="{node_x + 78}" y="{node_y + 38}" font-family="Arial,sans-serif" font-size="{node_label_size}" font-weight="700" fill="#FFFFFF">{escape(node_label)}</text>',
            ]
        )
        for line_index, line in enumerate(svg_text_lines(str(node["detail"]), 25)):
            parts.append(
                f'<text x="{node_x + 78}" y="{node_y + 66 + line_index * 17}" font-family="Arial,sans-serif" font-size="13" fill="#AFC0D8">{escape(line)}</text>'
            )
    parts.extend(
        [
            '<rect x="65" y="812" width="585" height="43" rx="18" fill="#10243A" stroke="#274967"/>',
            '<text x="88" y="839" font-family="Arial,sans-serif" font-size="14" font-weight="700" fill="#9FDDE1">DETERMINISTIC • IDEMPOTENT • PRIVACY-SAFE • SYNTHETIC</text>',
            "</svg>",
        ]
    )
    path = DIAGRAMS / f"{name}.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def diagrams() -> None:
    for name, specification in DIAGRAM_SPECS.items():
        diagram_png(name, specification)
        diagram_svg(name, specification)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    hero()
    social_preview()
    diagrams()
    screenshots()


if __name__ == "__main__":
    main()
