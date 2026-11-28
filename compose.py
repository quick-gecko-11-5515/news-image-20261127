#!/usr/bin/env python3
"""Deterministic 1024x1024 front-page composer for news-image-20261127.

Draws 'THE WORLD TODAY' front page for Friday 27 November 2026 using local
editorial photos in assets/ and DejaVu fonts, writing entry.png.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
OUTPUT_PATH = BASE_DIR / "entry.png"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

CANVAS_SIZE = 1024
MAX_PNG_BYTES = 1_048_576  # 1 MiB strict limit

# Color palette — prestige dark-mode broadsheet
BG_DARK = (11, 14, 20)
CARD_BG = (17, 22, 32)
STRIP_BG = (20, 26, 38)
FOOTER_BG = (16, 20, 29)
BORDER_SUBTLE = (38, 48, 66)
RULE_MUTED = (52, 64, 86)
GOLD = (218, 178, 82)
GOLD_SOFT = (168, 136, 62)
TEXT_PRIMARY = (246, 243, 236)
TEXT_BODY = (212, 219, 230)
TEXT_MUTED = (214, 220, 230)
ACCENT_RED = (212, 84, 72)

# Verified 27 November 2026 content
MASTHEAD = "THE WORLD TODAY"
DATELINE = "FRIDAY 27 NOVEMBER 2026"

HERO_KICKER = "ANKARA · GULF SECURITY"
HERO_HEADLINE = "TURKEY JOINS MECCA DEFENCE PACT"
HERO_SUBLINE = (
    "President Erdogan formally approved Turkey's ratification of the Mecca "
    "Joint Defence Agreement with Pakistan and Saudi Arabia, completing "
    "Ankara's accession to the pact — as the three countries' defence "
    "committee met in Islamabad on Friday."
)

LEFT_KICKER = "BOGOR · GOLD MINE FLOOD"
LEFT_HEADLINE_LINES = [
    "PONGKOR: ALL 13 BODIES IDENTIFIED,",
    "13 STILL MISSING",
]
LEFT_BODY = (
    "West Java police identified all 13 miners found dead in the flooded "
    "Pongkor illegal gold mine and handed the bodies to their families on "
    "Friday; the search for the 13 still trapped 100 metres underground "
    "continues."
)

RIGHT_KICKER = "BRUSSELS · FRIDAY OUTCOME"
RIGHT_HEADLINE_LINES = [
    "EU SUMMIT ENDS WITH NO DEAL ON",
    "BUDGET OR UKRAINE LOAN",
]
RIGHT_BODY = (
    "An extraordinary EU summit ended in the early hours of Friday with no "
    "deal on the 2028–2034 budget and no final decision on a €45 billion loan "
    "for Ukraine in 2027, though 24 states backed the proposal; talks resume "
    "in December."
)

BRIEFS = [
    "NZ COALITION ONE SEAT SHORT — LUXON NEEDS NEW ALLY",
    "KARACHI: MAN PULLED ALIVE AFTER 54 HOURS AS TOLL REACHES 8",
]

FOOTER_TEXT = "GAZA: 5 KILLED FRIDAY AS STRIKES CONTINUE DESPITE CEASEFIRE"


def load_font(filename: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / filename), size=size)


def fit_cover_crop(
    image: Image.Image,
    target_w: int,
    target_h: int,
    anchor_x: float = 0.5,
    anchor_y: float = 0.5,
    jpeg_quality: int | None = None,
) -> Image.Image:
    """Aspect-preserving cover crop with deterministic Lanczos resampling."""
    rgb = image.convert("RGB")
    src_w, src_h = rgb.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        crop_h = src_h
        crop_w = int(round(src_h * target_ratio))
    else:
        crop_w = src_w
        crop_h = int(round(src_w / target_ratio))

    max_x = max(0, src_w - crop_w)
    max_y = max(0, src_h - crop_h)
    left = int(round(max_x * anchor_x))
    top = int(round(max_y * anchor_y))
    cropped = rgb.crop((left, top, left + crop_w, top + crop_h))
    resized = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Subtle editorial contrast & color polish (fully deterministic)
    resized = ImageEnhance.Contrast(resized).enhance(1.05)
    resized = ImageEnhance.Color(resized).enhance(1.03)

    if jpeg_quality is not None:
        buf = io.BytesIO()
        resized.save(buf, format="JPEG", quality=jpeg_quality, subsampling=2)
        buf.seek(0)
        resized = Image.open(buf).convert("RGB")

    return resized


def add_bottom_vignette(photo: Image.Image, strength: int = 110, height_ratio: float = 0.28) -> Image.Image:
    """Apply a subtle dark bottom gradient so the photo transitions into dark cards."""
    w, h = photo.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    band_h = max(1, int(h * height_ratio))
    start_y = h - band_h
    for dy in range(band_h):
        t = dy / max(1, band_h - 1)
        alpha = int(round(strength * (t * t)))
        draw.line([(0, start_y + dy), (w, start_y + dy)], fill=(BG_DARK[0], BG_DARK[1], BG_DARK[2], alpha))
    return Image.alpha_composite(photo.convert("RGBA"), overlay).convert("RGB")


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        candidate = " ".join([*current, word])
        if not current or draw.textlength(candidate, font=font) <= max_width:
            current.append(word)
        else:
            lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    pos: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    tracking: float = 0.0,
    centered_x: float | None = None,
) -> float:
    """Draw single-line text with optional horizontal tracking."""
    if tracking == 0.0:
        w = draw.textlength(text, font=font)
        x = (centered_x - w / 2.0) if centered_x is not None else pos[0]
        draw.text((x, pos[1]), text, font=font, fill=fill)
        return w

    char_widths = [draw.textlength(ch, font=font) for ch in text]
    total_w = sum(char_widths) + tracking * max(0, len(text) - 1)
    x = (centered_x - total_w / 2.0) if centered_x is not None else pos[0]
    y = pos[1]
    for ch, cw in zip(text, char_widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += cw + tracking
    return total_w


def draw_multiline(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    lines: Iterable[str],
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    line_height: int,
) -> int:
    curr_y = y
    for line in lines:
        draw.text((x, curr_y), line, font=font, fill=fill)
        curr_y += line_height
    return curr_y


def vertical_center_y(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    top: int,
    bottom: int,
) -> float:
    """Compute top-left y so the rendered glyph bbox is optically centered in [top, bottom]."""
    bbox = draw.textbbox((0, 0), text, font=font)
    glyph_h = bbox[3] - bbox[1]
    return top + (bottom - top - glyph_h) / 2.0 - bbox[1]


def compose_front_page(photo_jpeg_quality: int | None = None) -> Image.Image:
    canvas = Image.new("RGB", (CANVAS_SIZE, CANVAS_SIZE), BG_DARK)
    draw = ImageDraw.Draw(canvas)

    # Fonts
    f_masthead = load_font("DejaVuSerif-Bold.ttf", 39)
    f_date = load_font("DejaVuSans-Bold.ttf", 14)
    f_hero_kicker = load_font("DejaVuSans-Bold.ttf", 12)
    f_hero_head = load_font("DejaVuSerif-Bold.ttf", 35)
    f_hero_sub = load_font("DejaVuSans.ttf", 14)
    f_panel_kicker = load_font("DejaVuSans-Bold.ttf", 11)
    f_panel_head = load_font("DejaVuSerif-Bold.ttf", 18)
    f_panel_body = load_font("DejaVuSans.ttf", 13)
    f_panel_body_sm = load_font("DejaVuSans.ttf", 12)
    f_brief_tag = load_font("DejaVuSans-Bold.ttf", 12)
    f_brief_text = load_font("DejaVuSans-Bold.ttf", 14)
    f_footer = load_font("DejaVuSans-Bold.ttf", 12)

    margin_x = 28
    content_w = CANVAS_SIZE - 2 * margin_x  # 968

    # ------------------------------------------------------------------
    # 1. MASTHEAD (y = 14 .. 89)
    # ------------------------------------------------------------------
    draw.rectangle([margin_x, 14, CANVAS_SIZE - margin_x, 16], fill=GOLD)
    draw_tracked_text(
        draw,
        (0, 21),
        MASTHEAD,
        f_masthead,
        TEXT_PRIMARY,
        tracking=3.5,
        centered_x=CANVAS_SIZE / 2.0,
    )

    date_y = 67
    date_w = draw_tracked_text(
        draw,
        (0, date_y),
        DATELINE,
        f_date,
        GOLD,
        tracking=2.2,
        centered_x=CANVAS_SIZE / 2.0,
    )
    date_mid_y = 75
    date_pad = 16
    left_rule_end = int(CANVAS_SIZE / 2.0 - date_w / 2.0 - date_pad)
    right_rule_start = int(CANVAS_SIZE / 2.0 + date_w / 2.0 + date_pad)
    draw.line([(margin_x, date_mid_y), (left_rule_end, date_mid_y)], fill=GOLD, width=1)
    draw.line([(right_rule_start, date_mid_y), (CANVAS_SIZE - margin_x, date_mid_y)], fill=GOLD, width=1)
    draw.line([(margin_x, 89), (CANVAS_SIZE - margin_x, 89)], fill=RULE_MUTED, width=1)

    # ------------------------------------------------------------------
    # 2. HERO SECTION (y = 97 .. 540)
    # ------------------------------------------------------------------
    hero_top = 97
    hero_bottom = 540
    draw.rectangle(
        [margin_x, hero_top, CANVAS_SIZE - margin_x, hero_bottom],
        fill=CARD_BG,
        outline=BORDER_SUBTLE,
        width=1,
    )

    hero_pad_x = 12
    hero_photo_x = margin_x + hero_pad_x
    hero_photo_y = hero_top + 10
    hero_photo_w = content_w - 2 * hero_pad_x  # 944
    hero_photo_h = 318

    with Image.open(ASSETS_DIR / "hero-mecca.jpg") as im_hero:
        hero_photo = fit_cover_crop(
            im_hero,
            hero_photo_w,
            hero_photo_h,
            anchor_x=0.5,
            anchor_y=0.74,
            jpeg_quality=photo_jpeg_quality,
        )
    hero_photo = add_bottom_vignette(hero_photo, strength=55, height_ratio=0.16)
    canvas.paste(hero_photo, (hero_photo_x, hero_photo_y))
    draw.rectangle(
        [hero_photo_x, hero_photo_y, hero_photo_x + hero_photo_w - 1, hero_photo_y + hero_photo_h - 1],
        outline=BORDER_SUBTLE,
        width=1,
    )

    # Hero text block below photo
    text_x = hero_photo_x + 4
    text_max_w = hero_photo_w - 8

    kicker_y = hero_photo_y + hero_photo_h + 9
    draw.rectangle([text_x, kicker_y + 2, text_x + 4, kicker_y + 14], fill=GOLD)
    draw_tracked_text(draw, (text_x + 11, kicker_y), HERO_KICKER, f_hero_kicker, GOLD, tracking=1.6)

    head_y = kicker_y + 19
    draw.text((text_x, head_y), HERO_HEADLINE, font=f_hero_head, fill=TEXT_PRIMARY)

    sub_y = head_y + 44
    sub_lines = wrap_text(draw, HERO_SUBLINE, f_hero_sub, text_max_w)
    draw_multiline(draw, text_x, sub_y, sub_lines[:2], f_hero_sub, TEXT_BODY, line_height=19)

    # ------------------------------------------------------------------
    # 3. TWO SIDE PANELS (y = 550 .. 888)
    # ------------------------------------------------------------------
    panel_top = 550
    panel_bottom = 888
    gutter = 18
    panel_w = (content_w - gutter) // 2  # 475

    panels = [
        (
            margin_x,
            ASSETS_DIR / "panel-mine.jpg",
            0.56,
            LEFT_KICKER,
            LEFT_HEADLINE_LINES,
            LEFT_BODY,
        ),
        (
            margin_x + panel_w + gutter,
            ASSETS_DIR / "panel-eu.jpg",
            0.62,
            RIGHT_KICKER,
            RIGHT_HEADLINE_LINES,
            RIGHT_BODY,
        ),
    ]

    for px, img_path, anchor_y, kicker, headline_lines, body in panels:
        draw.rectangle(
            [px, panel_top, px + panel_w, panel_bottom],
            fill=CARD_BG,
            outline=BORDER_SUBTLE,
            width=1,
        )
        # Subtle gold top rule on each panel
        draw.rectangle([px, panel_top, px + panel_w, panel_top + 2], fill=GOLD)

        pad = 12
        img_x = px + pad
        img_y = panel_top + 11
        img_w = panel_w - 2 * pad  # 451
        img_h = 170

        with Image.open(img_path) as im_panel:
            p_photo = fit_cover_crop(
                im_panel,
                img_w,
                img_h,
                anchor_x=0.5,
                anchor_y=anchor_y,
                jpeg_quality=photo_jpeg_quality,
            )
        p_photo = add_bottom_vignette(p_photo, strength=65, height_ratio=0.18)
        canvas.paste(p_photo, (img_x, img_y))
        draw.rectangle(
            [img_x, img_y, img_x + img_w - 1, img_y + img_h - 1],
            outline=BORDER_SUBTLE,
            width=1,
        )

        # Panel kicker
        pk_y = img_y + img_h + 9
        draw.rectangle([img_x, pk_y + 2, img_x + 3, pk_y + 12], fill=GOLD)
        draw_tracked_text(draw, (img_x + 9, pk_y), kicker, f_panel_kicker, GOLD, tracking=1.3)

        # Panel headline (clean balanced 2-line break)
        ph_y = pk_y + 17
        after_h = draw_multiline(draw, img_x, ph_y, headline_lines, f_panel_head, TEXT_PRIMARY, line_height=22)

        # Panel body — fit cleanly in 4 lines with balanced bottom breathing room
        pb_y = after_h + 6
        b_lines = wrap_text(draw, body, f_panel_body, img_w)
        if len(b_lines) <= 4:
            draw_multiline(draw, img_x, pb_y, b_lines, f_panel_body, TEXT_BODY, line_height=18)
        else:
            b_lines = wrap_text(draw, body, f_panel_body_sm, img_w)
            draw_multiline(draw, img_x, pb_y, b_lines[:4], f_panel_body_sm, TEXT_BODY, line_height=18)

    # ------------------------------------------------------------------
    # 4. BRIEFS STRIP (y = 898 .. 960)
    # ------------------------------------------------------------------
    brief_top = 898
    brief_bottom = 960
    draw.rectangle(
        [margin_x, brief_top, CANVAS_SIZE - margin_x, brief_bottom],
        fill=STRIP_BG,
        outline=BORDER_SUBTLE,
        width=1,
    )
    # Left gold label block
    tag_w = 88
    draw.rectangle([margin_x, brief_top, margin_x + tag_w, brief_bottom], fill=GOLD)
    tag_y = vertical_center_y(draw, "BRIEFS", f_brief_tag, brief_top, brief_bottom)
    draw_tracked_text(
        draw,
        (0, tag_y),
        "BRIEFS",
        f_brief_tag,
        BG_DARK,
        tracking=1.1,
        centered_x=margin_x + tag_w / 2.0,
    )

    brief_x = margin_x + tag_w + 16
    mid_div_y = (brief_top + brief_bottom) // 2

    draw.line(
        [(brief_x, mid_div_y), (CANVAS_SIZE - margin_x - 14, mid_div_y)],
        fill=BORDER_SUBTLE,
        width=1,
    )

    row_bands = [(brief_top, mid_div_y, BRIEFS[0]), (mid_div_y, brief_bottom, BRIEFS[1])]
    for band_top, band_bot, line in row_bands:
        ry = vertical_center_y(draw, line, f_brief_text, band_top, band_bot)
        dot_cy = (band_top + band_bot) // 2
        draw.ellipse([brief_x, dot_cy - 3, brief_x + 6, dot_cy + 3], fill=GOLD)
        draw.text((brief_x + 15, ry), line, font=f_brief_text, fill=TEXT_PRIMARY)

    # ------------------------------------------------------------------
    # 5. FOOTER LINE (y = 970 .. 1006)
    # ------------------------------------------------------------------
    foot_top = 970
    foot_bottom = 1006
    draw.rectangle(
        [margin_x, foot_top, CANVAS_SIZE - margin_x, foot_bottom],
        fill=FOOTER_BG,
        outline=BORDER_SUBTLE,
        width=1,
    )
    draw.rectangle([margin_x, foot_top, margin_x + 4, foot_bottom], fill=ACCENT_RED)
    foot_y = vertical_center_y(draw, FOOTER_TEXT, f_footer, foot_top, foot_bottom)
    draw_tracked_text(
        draw,
        (0, foot_y),
        FOOTER_TEXT,
        f_footer,
        TEXT_MUTED,
        tracking=0.9,
        centered_x=CANVAS_SIZE / 2.0 + 2,
    )

    return canvas


def save_under_limit(image_builder, output_path: Path) -> int:
    """Render deterministically and guarantee PNG stays strictly under 1 MiB."""
    for quality in (None, 88, 82, 76, 70, 64):
        img = image_builder(photo_jpeg_quality=quality)
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True, compress_level=9)
        data = buf.getvalue()
        if len(data) < MAX_PNG_BYTES:
            output_path.write_bytes(data)
            return len(data)
    raise RuntimeError("Failed to compress entry.png below 1 MiB")


def main() -> int:
    size_bytes = save_under_limit(compose_front_page, OUTPUT_PATH)
    print(f"Wrote {OUTPUT_PATH} ({size_bytes} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
