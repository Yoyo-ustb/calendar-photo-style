#!/usr/bin/env python3
"""Render the calendar-photo overlay while preserving the source image dimensions."""
from __future__ import annotations

import argparse
import calendar
import colorsys
from pathlib import Path
from typing import Iterable, Optional

from PIL import Image, ImageDraw, ImageFont

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
# Calm, non-red fallbacks used only when the extracted photo colors are too
# close to the background or fail the contrast check.
INS_FALLBACKS = [
    (247, 243, 232),  # milk white
    (211, 222, 210),  # sage
    (188, 208, 221),  # dusty blue
    (205, 196, 220),  # lavender
    (232, 220, 184),  # soft sand
    (96, 119, 110),   # deep sage
    (91, 113, 130),   # deep dusty blue
    (103, 99, 126),   # deep lavender
]
HANDWRITING_FONTS = [
    "/System/Library/Fonts/Noteworthy.ttc",
    "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf",
    "/System/Library/Fonts/Supplemental/Brush Script.ttf",
    "/System/Library/Fonts/MarkerFelt.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Italic.ttf",
]
SANS_FONTS = [
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def parse_color(value: str) -> tuple[int, int, int, int]:
    value = value.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError("accent must be a six-digit hex color such as #12A8DF")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4)) + (255,)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    values = []
    for channel in rgb:
        value = channel / 255.0
        values.append(value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4)
    return 0.2126 * values[0] + 0.7152 * values[1] + 0.0722 * values[2]


def contrast_ratio(first: tuple[int, int, int], second: tuple[int, int, int]) -> float:
    light = max(relative_luminance(first), relative_luminance(second))
    dark = min(relative_luminance(first), relative_luminance(second))
    return (light + 0.05) / (dark + 0.05)


def average_region(image: Image.Image, box: tuple[float, float, float, float]) -> tuple[int, int, int]:
    width, height = image.size
    left, top, right, bottom = box
    crop = image.convert("RGB").crop((int(width * left), int(height * top),
                                      int(width * right), int(height * bottom)))
    crop.thumbnail((48, 48), Image.Resampling.BILINEAR)
    pixels = list(crop.getdata())
    count = max(1, len(pixels))
    return tuple(sum(pixel[index] for pixel in pixels) // count for index in range(3))


def is_red(rgb: tuple[int, int, int]) -> bool:
    red, green, blue = (channel / 255.0 for channel in rgb)
    hue, saturation, _ = colorsys.rgb_to_hsv(red, green, blue)
    return saturation > 0.22 and (hue < 0.055 or hue > 0.945)


def pastelize(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    """Soften a photo color toward a warm white for an editorial palette."""
    ivory = (247, 243, 232)
    return tuple(round(channel * 0.72 + ivory[index] * 0.28) for index, channel in enumerate(rgb))


def adaptive_accent(image: Image.Image, portrait: bool) -> tuple[int, int, int, int]:
    """Choose a calm, photo-related accent and verify it remains legible."""
    thumb = image.convert("RGB").copy()
    thumb.thumbnail((160, 160), Image.Resampling.LANCZOS)
    quantized = thumb.quantize(colors=24, method=Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette() or []
    color_counts = quantized.getcolors() or []
    total = max(1, sum(count for count, _ in color_counts))
    extracted: list[tuple[float, tuple[int, int, int]]] = []
    for count, index in color_counts:
        offset = index * 3
        if offset + 2 >= len(palette):
            continue
        rgb = tuple(palette[offset : offset + 3])
        red, green, blue = (channel / 255.0 for channel in rgb)
        _, saturation, value = colorsys.rgb_to_hsv(red, green, blue)
        if saturation < 0.16 or value < 0.12 or value > 0.98 or is_red(rgb):
            continue
        frequency = count / total
        brightness_fit = 1.0 - min(1.0, abs(value - 0.62) / 0.62)
        score = 0.52 * saturation + 0.30 * frequency + 0.18 * brightness_fit
        extracted.append((score, pastelize(rgb)))
    if not extracted:
        pixels = list(thumb.getdata())
        average = tuple(sum(pixel[i] for pixel in pixels) // max(1, len(pixels)) for i in range(3))
        extracted = [(0.0, pastelize(average))]

    if portrait:
        number_background = average_region(image, (0.03, 0.03, 0.58, 0.36))
        grid_background = average_region(image, (0.05, 0.50, 0.95, 0.82))
    else:
        number_background = average_region(image, (0.03, 0.04, 0.58, 0.42))
        grid_background = average_region(image, (0.05, 0.72, 0.95, 0.98))

    whole_average = average_region(image, (0.0, 0.0, 1.0, 1.0))
    average_hue, average_saturation, _ = colorsys.rgb_to_hsv(
        *(channel / 255.0 for channel in whole_average)
    )
    candidates = [rgb for _, rgb in sorted(extracted, reverse=True)] + INS_FALLBACKS
    scored: list[tuple[float, float, tuple[int, int, int]]] = []
    seen = set()
    for rgb in candidates:
        if rgb in seen or is_red(rgb):
            continue
        seen.add(rgb)
        red, green, blue = (channel / 255.0 for channel in rgb)
        hue, saturation, _ = colorsys.rgb_to_hsv(red, green, blue)
        hue_distance = abs(hue - average_hue)
        hue_distance = min(hue_distance, 1.0 - hue_distance)
        hue_fit = 0.5 if average_saturation < 0.15 or saturation < 0.15 else 1.0 - hue_distance
        contrast = min(contrast_ratio(rgb, number_background), contrast_ratio(rgb, grid_background))
        contrast_fit = min(1.0, contrast / 3.0)
        calmness = 1.0 - min(1.0, max(0.0, saturation - 0.55) / 0.45)
        score = 0.40 * hue_fit + 0.30 * contrast_fit + 0.30 * calmness
        scored.append((score, contrast, rgb))

    if not scored:
        rgb = INS_FALLBACKS[0]
    else:
        # Legibility wins whenever the best style match is too close to either
        # text region. The fallback list stays within the requested calm palette.
        legible = [item for item in scored if item[1] >= 2.0]
        pool = legible or scored
        _, _, rgb = max(pool, key=lambda item: item[0] + min(item[1], 4.0) * 0.05)
    return tuple(int(channel) for channel in rgb) + (255,)


def first_existing(paths: Iterable[str], explicit: Optional[str] = None) -> str:
    candidates = [explicit] if explicit else []
    candidates.extend(paths)
    for path in candidates:
        if path and Path(path).exists():
            return path
    raise FileNotFoundError("No usable font found. Pass --sans-font and --hand-font explicitly.")


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, max(1, int(size)))


def centered_x(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, cx: float) -> int:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    return int(cx - (bbox[2] - bbox[0]) / 2)


def draw_calendar(draw: ImageDraw.ImageDraw, width: int, height: int, year: int, month: int,
                  sans_path: str, accent: tuple[int, int, int, int], portrait: bool) -> None:
    if portrait:
        base = width / 1440.0
        weekday_y = height * 0.535
        first_date_y = height * 0.592
        row_step = height * 0.0515
        left = width * 0.14
        right = width * 0.86
        weekday_size = 43 * base
        date_size = 43 * base
    else:
        base = height / 1080.0
        weekday_y = height * 0.770
        first_date_y = height * 0.815
        row_step = height * 0.035
        left = width * 0.09
        right = width * 0.91
        weekday_size = 34 * base
        date_size = 32 * base

    weekday_font = font(sans_path, weekday_size)
    date_font = font(sans_path, date_size)
    columns = [left + i * (right - left) / 6 for i in range(7)]
    labels = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

    for x, label in zip(columns, labels):
        draw.text((centered_x(draw, label, weekday_font, x), int(weekday_y)), label,
                  font=weekday_font, fill=accent)

    cal = calendar.Calendar(firstweekday=6)
    weeks = cal.monthdayscalendar(year, month)
    for row, week in enumerate(weeks):
        y = int(first_date_y + row * row_step)
        for col, day in enumerate(week):
            if not day:
                continue
            text = str(day)
            draw.text((centered_x(draw, text, date_font, columns[col]), y), text,
                      font=date_font, fill=(255, 255, 255, 255))


def render(args: argparse.Namespace) -> None:
    if not 1 <= args.month <= 12:
        raise ValueError("month must be between 1 and 12")
    source = Image.open(args.input)
    original_size = source.size
    if source.mode != "RGBA":
        base = source.convert("RGBA")
    else:
        base = source.copy()
    width, height = original_size
    portrait = height >= width
    sans_path = first_existing(SANS_FONTS, args.sans_font)
    hand_path = first_existing(HANDWRITING_FONTS, args.hand_font)
    accent = parse_color(args.accent) if args.accent else adaptive_accent(source, portrait)
    scale = (width / 1440.0) if portrait else (height / 1080.0)

    overlay = Image.new("RGBA", original_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    # Geometry is proportional to the reference canvas. No effects are applied.
    num_font = font(sans_path, 620 * scale if portrait else 430 * scale)
    year_font = font(sans_path, 64 * scale)
    hand_font = font(hand_path, 180 * scale if portrait else 125 * scale)
    month_num = f"{args.month:02d}"
    if portrait:
        num_xy = (int(width * 0.055), int(height * 0.045))
        year_xy = (int(width * 0.819), int(height * 0.058))
        hand_xy = (int(width * 0.335), int(height * 0.245))
    else:
        num_xy = (int(width * 0.055), int(height * 0.055))
        year_xy = (int(width * 0.84), int(height * 0.075))
        hand_xy = (int(width * 0.39), int(height * 0.31))
    draw.text(num_xy, month_num, font=num_font, fill=accent)
    draw.text(year_xy, str(args.year), font=year_font, fill=(255, 255, 255, 255))
    draw.text(hand_xy, MONTHS[args.month - 1], font=hand_font, fill=(255, 255, 255, 255))
    draw_calendar(draw, width, height, args.year, args.month, sans_path, accent, portrait)

    result = Image.alpha_composite(base, overlay)
    if result.size != original_size:
        raise RuntimeError("renderer changed image dimensions")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    save_format = "PNG" if out.suffix.lower() == ".png" else "JPEG"
    if save_format == "JPEG":
        result.convert("RGB").save(out, quality=95, subsampling=0)
    else:
        # Keep the source color mode when possible. RGB inputs remain RGB PNGs.
        result.convert("RGB" if source.mode == "RGB" else source.mode).save(out, format="PNG")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="source photo")
    parser.add_argument("--month", required=True, type=int, help="1-12")
    parser.add_argument("--year", type=int, default=2027)
    parser.add_argument("--output", required=True)
    parser.add_argument("--accent", help="override the automatically extracted accent, for example #12A8DF")
    parser.add_argument("--sans-font", help="path to bold sans-serif font")
    parser.add_argument("--hand-font", help="path to handwritten font")
    render(parser.parse_args())


if __name__ == "__main__":
    main()
