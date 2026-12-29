# Style reference extracted from the supplied samples

## Shared visual system

- Full-bleed original photo with no crop or tonal adjustment.
- Large two-digit month number at upper left, usually occupying roughly the top quarter of the frame.
- Flat, saturated month accent color. The accent is reused for the weekday row.
- White year at upper right, set in a bold sans-serif face.
- White handwritten month name crossing the lower portion of the large number. The writing is rounded, casual, slightly slanted, and has no outline or shadow.
- Calendar is a seven-column Sunday-first grid. Weekday labels are accent-colored. Date numerals are smaller and white.
- Portrait samples place the calendar in the lower-middle to lower third. Landscape variants should keep the grid near the bottom and increase horizontal spacing slightly.

## Accent color selection

The accent is selected from the input photo at render time. The renderer downsamples the image, quantizes its colors, ignores red and near-gray colors, softens extracted colors toward warm white, and scores them by photo harmony and contrast in the number and calendar areas.

If the selected color is too close to the photo, the renderer tries calm fallback colors. The fallback order includes milk white, sage, dusty blue, lavender, soft sand, deep sage, deep dusty blue, and deep lavender. The month number and weekday row must remain readable. A manual `--accent '#RRGGBB'` override remains available when explicitly requested.

## Font note

The supplied raster samples do not contain an embedded font file. The renderer therefore uses the closest installed handwritten face and a bold sans-serif fallback. Exact identity requires the user to provide the font file. The overlay geometry remains deterministic.
