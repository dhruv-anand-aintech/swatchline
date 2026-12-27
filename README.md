# Swatchline

![Three modes rendered by macOS Core Text](Swatchline.png)

Install the three TTFs from worker/public/Swatchline.zip. Select Swatchline Underline, Swatchline Ink or Swatchline Highlight and enable contextual alternates (calt). Type 186 C, 186C, 286 U or 286U. Use uppercase stock suffixes and a single ordinary space or no space. The 3,054 numeric codes cover coated and uncoated entries in the bundled dataset. Named colors and other libraries are outside this set.

The original text stays editable. Each matched code is a ligature, so cursor movement within it depends on the editor. Monochrome renderers show the plain label. Ink can have low contrast on a similarly colored background. Highlight chooses black or white using relative luminance. Actual appearance depends on support for COLR/CPAL v0 and contextual alternates.

These are approximate digital colors from [pantone-table 1.0.0-rc1](https://github.com/catdad-experiments/pantone-table), MIT license. Use a physical reference for print matching. Independent project. The base is [IBM Plex Mono](https://github.com/google/fonts/tree/main/ofl/ibmplexmono), modified and renamed under the SIL Open Font License.

Run build.py and verify.py with uv run --no-project --with fonttools --with brotli --with uharfbuzz python. Run python3 preview.py to generate Swatchline.html with embedded fonts, palette and download. The web project builds with npm ci and npm run build in worker.
