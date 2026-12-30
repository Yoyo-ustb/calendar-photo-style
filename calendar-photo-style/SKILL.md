---
name: calendar-photo-style
description: Create a monthly calendar photo overlay from a user-supplied image and month number while preserving the original pixels, dimensions, color, and composition. Use when the user asks for the January–December calendar-photo style shown in the supplied references, with large colored month numerals, a white handwritten month name, year, weekday row, and white date grid.
---

# Calendar Photo Style

## Goal

Turn one input photo and a month number into a calendar-style image that follows the supplied references. The photo is the source of truth for the background. Keep its exact pixel dimensions, crop, color, tone, and all existing content. Add only the calendar overlay.

## Important interpretation

The attached sample images are visual references. Treat their watermarks and any text already present in them as sample content, never as text to copy into a new result. Do not add a watermark. Do not redraw, retouch, recolor, sharpen, blur, or crop the input photo.

## Required inputs

- One raster image path or attached image.
- A month number from `1` to `12`.
- Year, optional. Default to `2027` because the supplied references use 2027.

If the user gives only an attached image and month number, use the first attached image as the source photo and use year `2027`.

## Preferred implementation

Use the bundled deterministic renderer instead of asking an image model to draw text. This keeps glyphs, positions, and the calendar arithmetic stable and leaves the photo pixels untouched.

从 GitHub 仓库根目录运行时：

```bash
python3 calendar-photo-style/scripts/render_calendar.py \
  --input /path/to/photo.jpg \
  --month 1 \
  --output /path/to/photo-calendar-01.jpg
```

安装到项目的 `.cursor/skills/` 后，从项目根目录运行时：

```bash
python3 .cursor/skills/calendar-photo-style/scripts/render_calendar.py \
  --input /path/to/photo.jpg \
  --month 1 \
  --output /path/to/photo-calendar-01.jpg
```

The script uses Pillow. Install it once if needed with `python3 -m pip install Pillow`. By default it extracts the accent color from the source photo.

## Rendering rules

1. Open the source image and record its original width, height, and mode.
2. Create an RGBA overlay with the exact same width and height. Never resize the source image.
3. Detect orientation from the original aspect ratio.
   - Portrait uses the reference layout. The large `MM` sits at upper left, the year at upper right, the handwritten month name crosses the lower part of the numerals, and the calendar begins around the lower middle.
   - Landscape keeps the same visual hierarchy and moves the calendar to the lower part of the frame with slightly wider column spacing.
4. Use a bold sans-serif face for `MM`, the year, weekdays, and dates. Use the nearest available rounded handwritten face for the month name. The renderer searches for `Noteworthy`, `Bradley Hand`, `Brush Script`, and `Marker Felt` in that order. If a supplied reference font is available, use that file explicitly.
5. The month name is white, rounded, handwritten, and slightly slanted. Do not add a shadow, outline, glow, texture, or decoration.
6. Choose one flat accent color by analyzing the input photo. Favor calm, Instagram-style colors such as muted sage, dusty blue, lavender, sand, or milk white. Avoid red and red-orange accents. Soften extracted colors toward a warm white before scoring them.
7. Review the contrast of the chosen accent against the large-number area and calendar area. If either area is too similar, try a pure fallback such as milk white, deep sage, dusty blue, or lavender until the month number and weekday row remain readable. Use `--accent '#RRGGBB'` only when the user explicitly requests a manual color.
8. Draw the calendar with Sunday first. Weekday labels use the accent color. Dates use small white text. Empty cells remain empty.
9. Preserve the original photo exactly under the overlay. Save as PNG for lossless output when exact pixels matter. JPEG is allowed only when the user explicitly requests it.
10. Review the rendered result once. If the accent is difficult to read, rerun color selection with the next calm fallback and review again. Do not add a shadow, outline, glow, or translucent backing box.

## Month and calendar correctness

Use the real Gregorian calendar for the requested year and month. Do not copy the date arrangement from a sample. The 2027 sample images are references for style only.

## Quality check

Before returning the result, check:

- output width and height equal input width and height
- original photo is unchanged outside overlay pixels
- `MM` is two digits with a leading zero
- month spelling is correct
- year is correct
- weekday order is `Sun Mon Tue Wed Thu Fri Sat`
- dates fall under the correct weekday columns
- no added shadow, outline, watermark, crop, or color filter
- accent is calm and photo-matched, with no red hue unless the user explicitly asks for red
- month number and weekday row are readable against their underlying photo regions

If the user asks for a different exact font or exact coordinates, ask for the font file or a marked-up reference and pass those values to the renderer rather than guessing.

## Examples

- `photo.jpg + 1` → `01`, `January`, 2027 calendar.
- `photo.jpg + 8 --year 2026` → `08`, `August`, 2026 calendar.
- For a landscape photo, use the same command. Orientation is detected automatically.
