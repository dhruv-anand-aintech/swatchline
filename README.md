# Swatchline

**A color font for PANTONE® codes and hex colors.** [Try it online](https://swatchline.aintech.link/) · [Watch the launch video](https://swatchline.aintech.link/launch.mp4?v=palette)

[Download Swatchline (TTF)](https://swatchline.aintech.link/Swatchline.zip?v=31) · [Download Swatchline Hex (TTF)](https://swatchline.aintech.link/Swatchline-Hex.zip) · [GitHub releases](https://github.com/dhruv-anand-aintech/swatchline/releases/latest)

Each ZIP contains Underline, Ink and Highlight. Extract and install the TTF files with Font Book on macOS or the Windows font installer. For web use, the [WOFF2 files](worker/public/) are available for the Pantone edition.

![Three modes rendered by macOS Core Text](Swatchline.png)

Install the three TTFs from worker/public/Swatchline.zip. Select Swatchline Underline, Swatchline Ink or Swatchline Highlight and enable contextual alternates (calt). Type 186 C, 186C, 286 U or 286U. Use uppercase suffixes and a single ordinary space or no space. There are 3,054 numeric coated and uncoated codes, plus 2,800 textile references from [pantone-tcx](https://github.com/pedroduke/pantone-tcx). Try `14-4812 TCX`, `144812TCX`, `14-4812 TPG` or `14-4812 TPX`. TPG and TPX use the TCX screen approximation. The font also recognizes 118 named inks, including `Orange 021 C`, `Reflex Blue U`, `Red 032 C` and `Process Blue U`. Use title case or uppercase.

The original text stays editable. Each matched code is a ligature, so cursor movement within it depends on the editor. Monochrome renderers show the plain label. Ink can have low contrast on a similarly colored background. Highlight chooses black or white using relative luminance. Actual appearance depends on support for COLR/CPAL v0 and contextual alternates.

These are approximate digital colors from [pantone-table 1.0.0-rc1](https://github.com/catdad-experiments/pantone-table), MIT license. Use a physical reference for print matching. PANTONE® is a trademark of Pantone LLC. Swatchline is an independent project with no affiliation or endorsement by Pantone. The color names are descriptive. See the [Arimo license](OFL.txt) and [palette license](package/LICENSE). The Pantone edition uses [Inter](https://github.com/rsms/inter) under the SIL Open Font License. Swatchline Hex uses Arimo. See the [Inter license](package/Inter-OFL.txt) and [TCX data license](package/tcx/LICENSE).

Run build.py and verify.py with uv run --no-project --with fonttools --with brotli --with uharfbuzz python. Run python3 preview.py to generate Swatchline.html with embedded fonts, palette and download. The web project builds with npm ci and npm run build in worker.

## Swatchline Hex

Install the three faces in worker/public/Swatchline-Hex.zip. Type #RGB or #RRGGBB in upper, lower or mixed case. The hash is required. The standalone font renders all 4,096 short colors exactly. For six digits it maps the leading nibble of each channel to one of eleven levels, for 1,331 possible colors. The browser's Exact RGB option draws the full colors on a canvas. The ordinary demo uses the actual OpenType fonts.

The Hex faces use contextual alternates and COLR/CPAL v0. They keep each digit separately editable. The font builder uses two contextual passes, first selecting red and green and then applying blue. Run hexfont.py and verify_hex.py using the same uv command as above.
