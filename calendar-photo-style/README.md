# Calendar Photo Style skill

This project skill creates a calendar overlay in the style of the supplied January–December references. It preserves the source photo dimensions and pixels, then adds deterministic text and calendar geometry.

## Use locally

```bash
python3 -m pip install Pillow
python3 calendar-photo-style/scripts/render_calendar.py \
  --input ./photo.jpg \
  --month 1 \
  --year 2027 \
  --output ./photo-calendar-01.png
```

The renderer automatically extracts an accent color from the photo so the month number and weekday row match its visual style. Use `--accent '#RRGGBB'` only for a manual override. Use `--hand-font /path/to/font.ttf` when you have the exact handwritten font file.

## Install the skill in another project

Keep the `calendar-photo-style/` folder intact when you download or extract this package. Copy it into that project's `.cursor/skills/` directory. The skill is project-scoped and can be committed to GitHub.

If you upload `calendar-photo-style.zip` to an Agent, ask it to extract the archive and copy the top-level `calendar-photo-style/` folder into `.cursor/skills/`.
