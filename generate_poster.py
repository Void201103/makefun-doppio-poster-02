#!/usr/bin/env python3
"""Render the Doppio poster (2048x1152) for the make.fun X-post bounty.

Design (decided in this session): deep indigo-navy canvas, lime-green
accents, the official Doppio logo (from the kit's RULES.txt SVG, dark
variant) top-left, one big hook line, three proof points with icons,
and a live meeting-notes card on the right with a waveform, a short
transcript and language chips. Deterministic: same input, same bytes.
"""
import random
from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "doppio-poster.png"

W, H = 2048, 1152
NAVY = (30, 30, 82)
LIME = (126, 211, 33)
CREAM = (244, 241, 234)
WHITE = (255, 255, 255)
DARK_TEXT = (43, 43, 86)
GREY_TEXT = (110, 110, 125)
GREEN_TEXT = (96, 160, 20)
ORANGE = (240, 102, 74)

FONT = str(HERE / "fonts" / "Outfit.ttf")


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, size)


def text(draw, xy, s, f, fill, stroke=0):
    draw.text(xy, s, font=f, fill=fill, stroke_width=stroke,
              stroke_fill=fill)


def logo_png() -> Image.Image:
    """Official Doppio logo, dark-background variant (#3B2C56 -> #F3EEE9)."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 330 100">'
        '<defs><clipPath id="y"><circle cx="42" cy="46" r="26"/>'
        '</clipPath></defs>'
        '<circle cx="42" cy="46" r="26" fill="#F3EEE9"/>'
        '<circle cx="62" cy="58" r="22" fill="#F0664A"/>'
        '<circle cx="62" cy="58" r="22" fill="#F4A47E" clip-path="url(#y)"/>'
        '<text x="100" y="68" font-family="Outfit" font-weight="700" '
        'font-size="50" fill="#F3EEE9">Dop'
        '<tspan fill="#F0664A">p</tspan>io</text></svg>'
    )
    raw = cairosvg.svg2png(bytestring=svg.encode(), output_width=700,
                           output_height=212)
    import io
    return Image.open(io.BytesIO(raw)).convert("RGBA")


def icon_no_bot(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LIME, width=7)
    # little robot head
    draw.rounded_rectangle([cx - 26, cy - 18, cx + 26, cy + 22],
                           radius=8, outline=LIME, width=6)
    draw.line([cx, cy - 18, cx, cy - 34], fill=LIME, width=6)
    draw.ellipse([cx - 5, cy - 39, cx + 5, cy - 29], fill=LIME)
    draw.ellipse([cx - 14, cy - 6, cx - 6, cy + 2], fill=LIME)
    draw.ellipse([cx + 6, cy - 6, cx + 14, cy + 2], fill=LIME)
    # slash
    draw.line([cx - r + 12, cy + r - 12, cx + r - 12, cy - r + 12],
              fill=LIME, width=8)


def icon_mic(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LIME, width=7)
    draw.rounded_rectangle([cx - 16, cy - 32, cx + 16, cy + 8],
                           radius=16, outline=LIME, width=6)
    draw.arc([cx - 26, cy - 8, cx + 26, cy + 40], start=0, end=180,
             fill=LIME, width=6)
    draw.line([cx, cy + 34, cx, cy + 44], fill=LIME, width=6)
    draw.line([cx - 14, cy + 44, cx + 14, cy + 44], fill=LIME, width=6)


def icon_arrow(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LIME, width=7)
    draw.line([cx - 22, cy + 22, cx + 22, cy - 22], fill=LIME, width=8)
    draw.line([cx + 22, cy - 22, cx - 2, cy - 22], fill=LIME, width=8)
    draw.line([cx + 22, cy - 22, cx + 22, cy + 2], fill=LIME, width=8)


def chip(draw, x, y, label):
    f = font(44)
    bbox = draw.textbbox((0, 0), label, font=f)
    w = bbox[2] - bbox[0] + 48
    h = 80
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=LIME)
    draw.text((x + 24, y + 12), label, font=f, fill=DARK_TEXT,
              stroke_width=1, stroke_fill=DARK_TEXT)
    return x + w + 16


def fit(draw, s, size, max_w):
    """Largest font size (<= size) whose width fits max_w. Deterministic."""
    while size > 40:
        f = font(size)
        if draw.textbbox((0, 0), s, font=f)[2] <= max_w:
            return f
        size -= 4
    return font(size)


def main() -> None:
    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img, "RGBA")

    # lime blobs, top-right and bottom-left, partly off-canvas
    draw.ellipse([1380, -560, 2480, 540], fill=LIME)
    draw.ellipse([-420, 1060, 620, 1700], fill=LIME)

    # official logo, top-left
    img.paste(logo_png(), (105, 100), logo_png())

    # headline, fitted to the space left of the card
    head1 = fit(draw, "Your AI note taker", 120, 940)
    head2 = fit(draw, "60+ languages", 120, 940)
    draw.text((88, 330), "Your AI note taker", font=head1, fill=WHITE,
              stroke_width=4, stroke_fill=WHITE)
    draw.text((88, 480), "60+ languages", font=head2, fill=LIME,
              stroke_width=4, stroke_fill=LIME)

    # three proof points
    rows = [
        (icon_no_bot, "No bot joins"),
        (icon_mic, "Audio not kept"),
        (icon_arrow, "Try free: heydoppio.com"),
    ]
    y = 690
    for icon, label in rows:
        icon(draw, 150, y, 55)
        text(draw, (240, y - 42), label, font(76), WHITE, stroke=2)
        y += 145

    # meeting-notes card
    card = [1060, 240, 1972, 1052]
    draw.rounded_rectangle(card, radius=58, fill=CREAM)
    text(draw, (1122, 296), "MEETING NOTES • LIVE", font(44), DARK_TEXT,
         stroke=1)
    draw.ellipse([1652, 312, 1676, 336], fill=GREEN_TEXT)
    text(draw, (1692, 296), "Recording", font(44), GREEN_TEXT, stroke=1)

    # waveform, deterministic
    rng = random.Random(7)
    x = 1122
    while x < 1900:
        hgt = rng.randint(22, 96)
        draw.rectangle([x, 452 - hgt // 2, x + 9, 452 + hgt // 2],
                       fill=LIME)
        x += 17

    # transcript
    lines = [
        ("09:32 • Sarah:", "Pricing discussed for Q1 rollout"),
        ("09:33 • Alex:", "Follow up with design team"),
        ("09:34 • Mei:", "Confirmed launch date"),
    ]
    y = 540
    for head, body in lines:
        text(draw, (1122, y), head, font(62), DARK_TEXT, stroke=1)
        text(draw, (1180, y + 78), body, font(56), GREY_TEXT)
        y += 132

    # language chips
    x = 1122
    for label in ("Hello", "Hola", "Bonjour", "Halo"):
        x = chip(draw, x, 956, label)

    img.save(OUT, "PNG")
    print(f"wrote {OUT} ({W}x{H})")


if __name__ == "__main__":
    main()
