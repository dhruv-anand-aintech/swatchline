# Swatchline

![Three modes rendered by macOS Core Text](Swatchline.png)

Install the three TTFs from worker/public/Swatchline.zip. Select Swatchline Underline, Swatchline Ink or Swatchline Highlight and enable contextual alternates (calt). Type 186 C, 186C, 286 U or 286U. Use uppercase stock suffixes and a single ordinary space or no space. The 3,054 numeric codes cover coated and uncoated entries in the bundled dataset. Named colors and other libraries are outside this set.

The original text stays editable. Each matched code is a ligature, so cursor movement within it depends on the editor. Monochrome renderers show the plain label. Ink can have low contrast on a similarly colored background. Highlight chooses black or white using relative luminance. Actual appearance depends on support for COLR/CPAL v0 and contextual alternates.

These are approximate digital colors from [pantone-table 1.0.0-rc1](https://github.com/catdad-experiments/pantone-table), MIT license. Use a physical reference for print matching. Independent project. The base is [Arimo](https://github.com/google/fonts/tree/main/ofl/arimo), modified and renamed under the SIL Open Font License.

Run build.py and verify.py with uv run --no-project --with fonttools --with brotli --with uharfbuzz python. Run python3 preview.py to generate Swatchline.html with embedded fonts, palette and download. The web project builds with npm ci and npm run build in worker.

## Swatchline Hex

Install the three faces in worker/public/Swatchline-Hex.zip. Type #RGB or #RRGGBB in upper, lower or mixed case. The hash is required. The standalone font renders all 4,096 short colors exactly. For six digits it maps the leading nibble of each channel to one of eleven levels, for 1,331 possible colors. The browser's Exact RGB option draws the full colors on a canvas. The ordinary demo uses the actual OpenType fonts.

The Hex faces use contextual alternates and COLR/CPAL v0. They keep each digit separately editable. The font builder uses two contextual passes, first selecting red and green and then applying blue. Run hexfont.py and verify_hex.py using the same uv command as above.
