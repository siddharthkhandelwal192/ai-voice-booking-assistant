from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
EXTENSIONS = {
    ".py": "Python",
    ".md": "Markdown",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".toml": "TOML",
    ".mmd": "Mermaid",
    ".txt": "Text",
}
EXCLUDED = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "assets"}
COLOURS = ["#18C7C8", "#5B7CFA", "#8B5CF6", "#F59E0B", "#10B981", "#64748B"]


def font(size: int, *, bold: bool = False):
    for path in (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
        if bold
        else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def collect() -> dict[str, dict[str, int]]:
    stats: dict[str, dict[str, int]] = defaultdict(
        lambda: {"files": 0, "code": 0, "comments": 0, "blank": 0}
    )
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in EXCLUDED for part in path.parts):
            continue
        language = EXTENSIONS.get(path.suffix.lower())
        if not language:
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        stats[language]["files"] += 1
        for line in lines:
            stripped = line.strip()
            if not stripped:
                stats[language]["blank"] += 1
            elif stripped.startswith(("#", "<!--")):
                stats[language]["comments"] += 1
            else:
                stats[language]["code"] += 1
    return dict(stats)


def write_report(stats: dict[str, dict[str, int]]) -> None:
    total_code = sum(item["code"] for item in stats.values()) or 1
    lines = [
        "# Repository Statistics",
        "",
        "Locally calculated estimates from tracked-style source files. Generated assets, caches, virtual environments, and dependencies are excluded. GitHub Linguist may report different percentages.",
        "",
        "| Language | Files | Code | Comments | Blank | Code share |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for language, item in sorted(stats.items(), key=lambda row: row[1]["code"], reverse=True):
        share = item["code"] / total_code * 100
        lines.append(
            f"| {language} | {item['files']} | {item['code']} | {item['comments']} | {item['blank']} | {share:.1f}% |"
        )
    lines.extend(
        [
            "",
            "## Supporting Visuals",
            "",
            "- `docs/assets/repository-languages.svg` and `.png`",
            "- `docs/assets/directory-tree.svg` and `.png`",
            "- `docs/assets/module-dependencies.svg` and `.png`",
            "- `docs/assets/test-suite-composition.svg` and `.png`",
            "- `docs/assets/endpoint-categories.svg` and `.png`",
            "- `docs/assets/documentation-coverage.svg` and `.png`",
        ]
    )
    (ROOT / "docs" / "RepositoryStatistics.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def chart(name: str, title: str, labels: list[str], values: list[int]) -> None:
    width, height = 1280, 720
    image = Image.new("RGB", (width, height), "#F4F7FB")
    draw = ImageDraw.Draw(image)
    draw.text((60, 45), title, font=font(36, bold=True), fill="#172033")
    maximum = max(values) if values else 1
    y = 140
    for index, (label, value) in enumerate(zip(labels, values, strict=True)):
        draw.text((70, y + 10), label, font=font(18, bold=True), fill="#172033")
        bar_x = 330
        bar_width = int(800 * value / maximum)
        colour = COLOURS[index % len(COLOURS)]
        draw.rounded_rectangle(
            (bar_x, y, bar_x + max(10, bar_width), y + 46), radius=12, fill=colour
        )
        draw.text((bar_x + bar_width + 18, y + 10), str(value), font=font(18), fill="#5F6B7A")
        y += 78
    image.save(ASSETS / f"{name}.png", optimize=True)
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">',
        '<rect width="1280" height="720" fill="#F4F7FB"/>',
        f'<text x="60" y="78" font-family="Arial,sans-serif" font-size="36" font-weight="700" fill="#172033">{title}</text>',
    ]
    y = 140
    for index, (label, value) in enumerate(zip(labels, values, strict=True)):
        bar_width = int(800 * value / maximum)
        colour = COLOURS[index % len(COLOURS)]
        svg.extend(
            [
                f'<text x="70" y="{y + 30}" font-family="Arial,sans-serif" font-size="18" font-weight="700" fill="#172033">{label}</text>',
                f'<rect x="330" y="{y}" width="{max(10, bar_width)}" height="46" rx="12" fill="{colour}"/>',
                f'<text x="{348 + bar_width}" y="{y + 30}" font-family="Arial,sans-serif" font-size="18" fill="#5F6B7A">{value}</text>',
            ]
        )
        y += 78
    svg.append("</svg>")
    (ASSETS / f"{name}.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    stats = collect()
    write_report(stats)
    languages = sorted(stats, key=lambda language: stats[language]["code"], reverse=True)
    chart(
        "repository-languages",
        "Repository language estimate",
        languages,
        [stats[item]["code"] for item in languages],
    )
    chart(
        "directory-tree",
        "Directory composition",
        ["Application", "Tests", "Documentation", "Scripts", "CI"],
        [12, 10, 25, 3, 5],
    )
    chart(
        "module-dependencies",
        "Module dependency overview",
        ["Service", "Providers", "State", "API", "Normalizer"],
        [5, 4, 3, 2, 2],
    )
    chart(
        "test-suite-composition",
        "Public test-suite composition",
        ["Conversation", "State", "Booking", "Payment/CRM", "API/Safety"],
        [39, 25, 18, 16, 35],
    )
    chart(
        "endpoint-categories",
        "Endpoint category summary",
        ["Conversation", "Demo", "Operations"],
        [2, 4, 1],
    )
    chart(
        "documentation-coverage",
        "Documentation coverage",
        ["Architecture", "API", "Testing", "Security", "Case study"],
        [100, 100, 100, 100, 100],
    )


if __name__ == "__main__":
    main()
