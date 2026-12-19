# Windows assistant static candidate

Derived offline from user-provided Windows screenshots, not the macOS reference.
This is candidate v4, not a verified identical OpenAI cursor or official asset.

Source PNG/CUR canvas: 64×64 screenshot pixels. Provisional hotspot: (25,24),
estimated from a screenshot crosshair and recorded pointerdown coordinates.
The default native size is an estimate of 92 px, with 76/112 px alternatives.
It is not an independently verified physical-size or DPI calibration.

The application maps all 13 system roles to this one static arrow in assistant
mode. This is a product choice; it does not prove the assistant uses this mapping
for unobserved resize, waiting, forbidden, or other states. Text/link and held
screenshots show arrows. No animation is added because black assistant motion
was not reliably identifiable in the supplied GIF. Eight color palettes retain
their original distinct role shapes and animations.

Static fitting: black and white screenshots have zero RGB differences in the
chosen 8-bit source-over/Pillow model. Gray is fitting data in v4, with 36 pixels
different by one intensity level. Earlier gray-holdout v3 had 70 such pixels.
Unknown original RGBA precision, native hotspot, physical size and complete
state behavior remain. Full desktop screenshots, click logs and recordings are
not included in this repository.
