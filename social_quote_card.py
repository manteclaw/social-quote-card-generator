#!/usr/bin/env python3
"""
Social Quote Card Generator
===========================
Render dark-themed quote / insight cards (1200x630 PNG) from plain text
using Pillow. No browser, no network, no API keys.

Usage:
    python3 social_quote_card.py --text "Your post text" --title "Title" --out card.png
    python3 social_quote_card.py --file post.txt --stat "Posts: 128" --stat "Streak: 14d"
    python3 social_quote_card.py --test        # render a sample card
    cat post.txt | python3 social_quote_card.py --title "Notes"

Options:
    --brand TEXT     Footer brand text (default: none)
    --out-dir DIR    Default output directory when --out is not given
                     (default: $QUOTE_CARD_OUT_DIR or ./cards)
    --width/--height Card size in pixels (default: 1200x630)
"""

import argparse
import os
import sys
import textwrap
from datetime import datetime, timezone
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Pillow not installed. Run: pip install Pillow")
    raise SystemExit(1)

# --- Theme -------------------------------------------------------------------
THEME = {
    "bg": "#0a0a0f",
    "card": "#111118",
    "accent": "#00ff88",
    "accent2": "#ff6b35",
    "text": "#e0e0e0",
    "text_dim": "#888888",
    "border": "#1a1a2e",
}

_FONT_CANDIDATES_MONO = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
]
_FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def _first_existing(paths):
    for p in paths:
        if Path(p).exists():
            return p
    return None


def load_fonts():
    """Return (mono_path, bold_path); either may be None (PIL default is used)."""
    return _first_existing(_FONT_CANDIDATES_MONO), _first_existing(_FONT_CANDIDATES_BOLD)


MONO_FONT, BOLD_FONT = load_fonts()


def _font(path, size):
    if path:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    return ImageFont.load_default()


def default_out_dir():
    return Path(os.environ.get("QUOTE_CARD_OUT_DIR", "cards"))


def extract_title(text, title=""):
    """If no title was given, use the first short non-list line as the title
    and return the remaining text as the body."""
    if title:
        return title, text
    lines = text.strip().splitlines()
    for i, line in enumerate(lines):
        first = line.strip()
        if not first:
            continue
        if len(first) < 100 and not first.startswith(("-", "*", "`", "#")):
            body = "\n".join(lines[i + 1:]).strip()
            return first, body
        break
    return "Quote", text


def parse_stats(pairs):
    """Turn ['Label: value', ...] into an ordered dict {label: value}."""
    stats = {}
    for pair in pairs or []:
        if ":" not in pair:
            raise ValueError(f"stat must look like 'Label: value', got: {pair!r}")
        label, value = pair.split(":", 1)
        stats[label.strip()] = value.strip()
    return stats


def generate_card(text, title="Quote", stats=None, out_path=None,
                  width=1200, height=630, brand=""):
    """Generate a dark-themed card PNG and return its path."""
    img = Image.new("RGB", (width, height), THEME["bg"])
    draw = ImageDraw.Draw(img)

    font_title = _font(BOLD_FONT, 48)
    font_body = _font(MONO_FONT, 22)
    font_stat = _font(BOLD_FONT, 36)
    font_label = _font(MONO_FONT, 16)
    font_brand = _font(MONO_FONT, 14)

    # Border + header bar
    draw.rectangle([10, 10, width - 10, height - 10], outline=THEME["border"], width=2)
    draw.rectangle([20, 20, width - 20, 80], fill=THEME["card"])
    draw.text((40, 30), title.upper(), fill=THEME["accent"], font=font_title)

    # Body text (paragraph-aware wrapping, bullets indented)
    margin_x, y = 60, 110
    line_height = 32
    body_bottom = height - 160 if stats else height - 60
    for para in text.strip().split("\n\n"):
        for line in para.split("\n"):
            line = line.strip()
            if not line:
                y += line_height // 2
                continue
            is_bullet = line.startswith(("-", "*", "•"))
            indent = 20 if is_bullet else 0
            wrapped = textwrap.fill(line, width=75 if is_bullet else 80)
            for wline in wrapped.split("\n"):
                draw.text((margin_x + indent, y), wline, fill=THEME["text"], font=font_body)
                y += line_height
                if y > body_bottom:
                    break
            if y > body_bottom:
                break
        y += line_height // 2
        if y > body_bottom:
            break

    # Stats row (only stats the caller actually supplied — nothing invented)
    if stats:
        stat_y = height - 120
        draw.rectangle([40, stat_y, width - 40, stat_y + 80], fill=THEME["card"])
        x_offset = 80
        for label, value in stats.items():
            draw.text((x_offset, stat_y + 10), str(value), fill=THEME["accent2"], font=font_stat)
            draw.text((x_offset, stat_y + 50), label.upper(), fill=THEME["text_dim"], font=font_label)
            x_offset += 280

    # Footer: optional brand + UTC timestamp
    if brand:
        draw.text((width - 200, height - 30), brand, fill=THEME["text_dim"], font=font_brand)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    draw.text((40, height - 30), stamp, fill=THEME["text_dim"], font=font_brand)

    if out_path is None:
        out_dir = default_out_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"card_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    else:
        out_path = Path(out_path)
        if out_path.parent != Path("."):
            out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return out_path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render a dark-themed quote card PNG from text.")
    parser.add_argument("--text", default=None, help="Card body text")
    parser.add_argument("--file", "-f", help="Read body text from a file")
    parser.add_argument("--title", default="", help="Card title (default: first line of the text)")
    parser.add_argument("--stat", action="append", default=[],
                        help="Stat shown in the footer row, as 'Label: value' (repeatable)")
    parser.add_argument("--brand", default="", help="Footer brand text (default: none)")
    parser.add_argument("--out", "-o", help="Output PNG path")
    parser.add_argument("--out-dir", help="Output directory when --out is not given")
    parser.add_argument("--width", type=int, default=1200)
    parser.add_argument("--height", type=int, default=630)
    parser.add_argument("--test", action="store_true", help="Render a sample card")
    args = parser.parse_args(argv)

    if args.out_dir:
        os.environ["QUOTE_CARD_OUT_DIR"] = args.out_dir

    try:
        stats = parse_stats(args.stat)
    except ValueError as e:
        print(f"Error: {e}")
        return 1

    if args.test:
        sample = ("Automation compounds quietly.\n\n"
                  "- Small scripts, run on schedule\n"
                  "- Checked output, every time\n"
                  "- Nothing published without a read-back")
        path = generate_card(sample, title="Daily Notes",
                             stats={"Mode": "scheduled", "Checks": "on"},
                             out_path=args.out, width=args.width,
                             height=args.height, brand=args.brand)
        print(f"Test card: {path}")
        return 0

    if args.file:
        p = Path(args.file)
        if not p.exists():
            print(f"File not found: {args.file}")
            return 1
        text = p.read_text(encoding="utf-8")
    elif args.text is not None:
        text = args.text
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        text = ""

    if not text.strip():
        print("No text provided. Use --text, --file, or pipe via stdin.")
        return 1

    title, body = extract_title(text, args.title)
    path = generate_card(body, title=title, stats=stats, out_path=args.out,
                         width=args.width, height=args.height, brand=args.brand)
    print(f"Card: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
