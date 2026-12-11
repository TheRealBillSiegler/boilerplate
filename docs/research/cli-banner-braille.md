# Rendering a raster logo as a braille banner in a Python CLI

2026-10-09. Scope: how to map a small raster logo to braille dots, size it for a cell grid of unknown aspect, and gate decorative output, from primary sources only (source code read at the pinned commits listed under Sources, plus first-party docs).

## Recommendation

1. Keep the maintainer's own renderer; add no runtime dependency for the dot mapping. No surveyed library does area-averaged, grid-fitted 2x4 braille from a mask: chafa picks best-fit symbols from an 8x8 bitmap and ships as native LGPL-3.0 code with no Python 3.14 wheel ([chafa.py wheels][pypi-chafa]); drawille is AGPL-3.0+ and sets points only ([drawille.py L43-L49][drawille-map], [setup.py L9][drawille-lic]); timg, viu, term-image, textual-image and rich-pixels contain no braille code (searched, no match). Reuse Rich (already a dependency) for styles and color downgrading.
2. Bake the dot masks at development time if the runtime should avoid Pillow: the logo is a fixed 128x128 asset, so the 8-12 row variants at the default aspect can ship as strings, and only an aspect override needs resampling. This is a design judgment, not something a source prescribes.
3. Default the cell aspect (height/width) to 2.25 and expose an override. The measured range 2.23-2.57 plus the 2.0 produced by several fonts and terminals ([Q2](#2-learning-the-cell-size-at-runtime), [Q3](#3-who-draws-the-dots)) has a geometric midpoint of 2.27 (√(2.0 × 2.57)), rounded to 2.25, the cell shape of the maintainer's own VS Code screenshots; either value bounds the distortion at about 13% either way. Chafa's default is 2.0 (10x20 cells, [chicle-options.c L2056-L2057][chafa-defaults]); textual-image falls back to the same 10x20 ([_terminal.py L127-L130][ti-probe]).
4. Do not query the terminal for cell size at help time. VS Code's pixel report is a rounded CSS-pixel integer ([CoreBrowserTerminal.ts L1144-L1147][xt-report]), Windows Terminal answers a fixed virtual 10x20 ([SixelParser.cpp L20-L29][wt-sixel]), and every working probe needs raw mode plus a timeout (chafa: up to 5.0 s, [chicle-options.h L65][chafa-probe-default]). Read `TIOCGWINSZ` pixel fields on POSIX only, behind timg's plausibility test ([term-query.cc L380-L400][timg-query]); otherwise use the default.
5. Keep area averaging, the 50% threshold and no dithering. Chafa defaults dithering to none for symbol output ([chicle-options.c L304-L306][chafa-dither]); a flat-color alpha mask has no tonal range for dithering to preserve (my inference, no source states it for logos).
6. Keep the vertical grid-fit, and treat it as exact only on uniform-lattice renderers. Kitty, Ghostty and WezTerm space the four dot rows evenly through the cell boundary; xterm.js custom glyphs and fonts do not ([Q3](#3-who-draws-the-dots)), so equal dot-row pitch renders as up to 0.3 dot pitch of error there (derived, see Q3).
7. Color: set the blue as a truecolor Rich `Style` and let Rich downgrade ([Rich console docs][rich-console], [console.py L789-L812][rich-detect]); set the prompt to Rich's `default` color so it follows the theme ([Rich style docs][rich-style]). Skip OSC 10/11 queries: they cost the same round-trip as the cell-size query and the `default` color already adapts.
8. Gate the banner on `Console.is_terminal` and not `is_dumb_terminal` ([console.py L931-L988][rich-tty]), on top-level `--help` only, and provide a project opt-out variable. `NO_COLOR` by itself only removes color ([no-color.org][nocolor], [Rich docs][rich-console]), but this project's CLI contract is stricter: under `NO_COLOR`, `--color never` or `BOILERPLATE_ACCESSIBLE` it allows printable ASCII only ([05-cli-reference.md §Terminal Accessibility](../design/05-cli-reference.md#terminal-accessibility)), so braille cannot print there and the banner is skipped. Only NVDA's behavior is documented for braille characters (silent at its default symbol level); JAWS, VoiceOver and Narrator are unverified ([Q6](#6-accessibility-and-conventions)).

## 1. How established tools map pixels to braille

Unicode braille is a 2x4 dot grid per cell: bits 0-2 fill the left column top to bottom, bits 3-5 the right column, bits 6 and 7 the bottom row ([drawille.py L43-L49][drawille-map], [chafa-symbols.c L236-L256][chafa-braille]).

| Tool | Licence | Braille output | Aspect assumption or detection | Sampling and threshold | Color per cell |
|---|---|---|---|---|---|
| chafa (C library and CLI) | LGPL-3.0 for library and CLI ([README L21][chafa-readme]) | Yes: U+2800-28FF modeled as 8x8 coverage bitmaps with dots at columns 1-2 and 5-6, rows 0, 2, 4, 6 ([chafa-symbols.c L236-L276][chafa-braille]) | Default 10x20 cell ([chicle-options.c L2056-L2057][chafa-defaults]); `--font-ratio=W/H`, default 1/2 ([L255-L256][chafa-help]); derives from `TIOCGWINSZ` pixels, else probes `CSI 14t`/`16t` ([chicle-options.c L2210-L2232][chafa-derive], [chafa-term.c L983-L990][chafa-probe]) | Matches a 64-bit cell bitmap against symbol bitmaps and keeps up to 8 candidates ([chafa-canvas.c L51][chafa-cands], [chafa-symbol-map.c L1189][chafa-find]); dither default none for symbols ([L304-L306][chafa-dither]); `--threshold` is an alpha cutoff ([L316][chafa-thresh]) | Foreground and background chosen per cell; `--fg-only` leaves the background alone ([L326-L327][chafa-fgonly]) |
| chafa.py (CPython binding) | LGPL-3.0 ([pyproject.toml L8][chafapy-lic]) | Through libchafa | Exposes cell geometry on the canvas config ([canvas_config.py L251-L270][chafapy-cell]) | As chafa | As chafa |
| timg | GPL-2.0 ([LICENSE][timg-lic]) | No: half and quarter blocks only ([unicode-block-canvas.cc L84-L87][timg-blocks]) | `TIOCGWINSZ` pixels if `xpixel >= 2*cols` and `ypixel >= 4*rows`, else `CSI 16t` ([term-query.cc L380-L400][timg-query]); stretch `0.5*font_h/font_w` ([timg.cc L822-L828][timg-stretch]) | Not applicable | Two colors per block cell |
| viu / viuer | MIT ([viu][viu-lic], [viuer][viuer-lic]) | No: half blocks | Each text row is two image rows ([printer/mod.rs L126-L137][viuer-resize]) | Resize with CatmullRom ([L132-L136][viuer-resize]) | Foreground and background per cell |
| term-image | MIT ([pyproject.toml L21][ti-lic]) | No (no braille match in the repository) | `TIOCGWINSZ`, else `CSI 16t` + `14t` + DA1 sentinel ([utils.py L404-L473][termimage-cell]); fallback ratio (1, 2) ([__init__.py L146-L152][termimage-ratio]); POSIX-only (`import fcntl`) | Not applicable | Not applicable |
| textual-image | LGPL-3.0-or-later ([pyproject.toml L38][textimg-lic]) | No (no braille match) | `TIOCGWINSZ`, else `CSI 16t` batched with DA1, 2.0 s timeout, fallback 10x20 ([_terminal.py L23, L57-L132][ti-probe]) | Not applicable | Not applicable |
| rich-pixels | MIT ([LICENSE][richpix-lic]) | No: half blocks `▄` | Rows paired in twos ([_renderer.py L84-L123][richpix]) | `Resampling.NEAREST` resize ([L42-L43][richpix-resize]) | Foreground and background per cell |
| drawille | AGPL-3.0+ ([setup.py L9][drawille-lic]) | Yes, point set/unset ([drawille.py L116-L129][drawille-set]) | None | None; the caller supplies points | None |
| plotext | MIT ([setup.py L50][plotext-lic]) | Yes, as a plot marker ([marker.rst L60-L72][plotext-marker]) | None | Data points; implementation in `_kernel/cpp` not read | Not read |
| btop | Apache-2.0 ([LICENSE][btop-lic]) | Yes, graph glyph tables with 5x5 levels ([btop_draw.cpp L89-L103][btop-sym]) | None | Values clamped to 0-100, two samples per glyph ([L405, L450][btop-clamp]) | Gradient by value ([L465][btop-grad]) |

Findings:

- Only chafa treats the cell as a pixel region matched against symbol shapes; every other braille user (drawille, plotext, btop) plots points or values and has no image sampling.
- Chafa models braille dots as a uniform lattice (rows 0, 2, 4, 6 of 8 give pitch H/4 including across the cell boundary); this differs from several renderers measured in [Q3](#3-who-draws-the-dots).
- Chafa derives the font ratio from measured cell pixels in symbol mode only when `--font-ratio` is unset ([chicle-options.c L2224-L2233][chafa-derive]); otherwise `--font-ratio` overrides the detected value.
- Library verdict: no library should run at help time. Chafa is the only proven image-to-braille engine; its LGPL-3.0 terms permit dynamic linking, but the wheel set stops at CPython 3.13 and the sdist needs a native build ([PyPI file list][pypi-chafa]). Using the chafa CLI offline to preview a render is harmless; its output does not apply the equal-bar grid-fit.

## 2. Learning the cell size at runtime

| Terminal | `TIOCGWINSZ` pixel fields | `CSI 14t` / `16t` / `18t` | Other |
|---|---|---|---|
| VS Code (xterm.js + node-pty) | node-pty zeroes them at spawn ([pty.cc L339-L342][nodepty-spawn]); VS Code passes `css.canvas` size on resize ([terminalInstance.ts L2107-L2110][vsc-px], [terminalProcess.ts L555-L562][vsc-resize]), so POSIX children may see CSS-pixel totals after the first resize (unverified whether the first resize precedes a typical command). On Windows, ConPTY takes character counts only ([CreatePseudoConsole][ms-cpc]) | xterm.js default `windowOptions: {}` answers nothing ([OptionsService.ts L53][xt-opts]); VS Code enables `getWinSizePixels`, `getCellSizePixels`, `getWinSizeChars` ([xtermTerminal.ts L285-L289][vsc-xterm]); replies use `css.cell` size rounded with `toFixed(0)` ([CoreBrowserTerminal.ts L1144-L1147][xt-report]) | Release in which VS Code first enabled these: unverified |
| Windows Terminal and ConPTY | Not applicable: no `TIOCGWINSZ` on Windows (textual-image raises `OSError`, [_win32.py L21-L22][ti-win]) | Answers 14/16/18; pixel replies are a fixed virtual cell, 10x20 by default ([adaptDispatch.cpp L3509-L3522][wt-dispatch], [SixelParser.cpp L20-L29][wt-sixel]); Terminal core builds `AdaptDispatch` ([Terminal.cpp L55][wt-core]) | `GetCurrentConsoleFontEx` has no VT equivalent and is documented as not recommended ([MS Learn][ms-font]); whether ConPTY forwards the reply to a child unchanged: unverified |
| kitty | Filled from window dimensions ([child-monitor.c L705-L708][kitty-pty]) | Answers 14/16/18 from `cell_size` ([screen.c L3224-L3256][kitty-report]) | |
| WezTerm | `pixel_width`/`pixel_height` passed to the pty ([unix.rs L29, L184][wez-pty]) | Answers `16t` as `pixel/cols` integer division ([terminalstate/mod.rs L2155-L2162][wez-16t]) | iTerm2-style OSC 1337 `ReportCellSize` ([performer.rs L819][wez-iterm]) |
| Ghostty | Set from `screen_size` at pty open ([Exec.zig L903-L909][gh-pty]) | Answers 14/16/18 ([size_report.zig L5-L15][gh-report]) | In-band size reports, mode 2048 ([modes.zig L386][gh-2048]) |
| Alacritty | `cols * cell_width` ([tty/unix.rs L433-L435][alac-pty]) | `14t` and `18t` handlers only; no cell-size handler found ([term/mod.rs L2259-L2275][alac-report]) | |
| iTerm2 | Unverified | Not stated in its escape-code docs | OSC 1337 `ReportCellSize` returns height, width in points plus scale ([iTerm2 docs][iterm-docs]) |
| Linux and POSIX baseline | Struct fields are marked `unused` in the man page; terminals fill them by convention ([TIOCGWINSZ(2const)][man-winsz]) | xterm defines the three sequences and a resource to disable them ([ctlseqs][ctlseqs]); the `allowWindowOps` default was not readable in the fetched manual: unverified | Python exposes only `(columns, lines)` ([os.get_terminal_size][py-size]) |

Cost and risk of a round-trip:

- Chafa's probe enters raw mode, sends default fg, default bg, `18t`, `14t`, `16t` and DA1, then waits for a response, bounded by `--probe` seconds ([chafa-term.c L971-L1040][chafa-probe], default 5.0 s at [chicle-options.h L65][chafa-probe-default]).
- DA1 serves as the end-of-reply sentinel in chafa, term-image and textual-image ([utils.py L443-L446][termimage-cell], [_terminal.py L73-L110][ti-probe]); a terminal that ignores DA1 stalls until the timeout.
- Windows needs `ENABLE_VIRTUAL_TERMINAL_INPUT` set on the console input handle and `WaitForSingleObject` for the timeout ([_win32.py L36-L55][ti-win]).
- Term-image ships POSIX-only (`import fcntl`, [utils.py L48][termimage-fcntl]) and its docs warn that Windows drawing "doesn't work completely well" ([faqs.rst L9-L16][termimage-faq]).
- timg and term-image cache results; neither prints a diagnostic when a terminal returns zeros beyond the verbose note ([timg.cc L1000-L1015][timg-verbose]).

## 3. Who draws the dots

| Renderer | Draws braille itself | Dot geometry (fraction of cell) | Control |
|---|---|---|---|
| xterm.js main branch (VS Code with GPU acceleration) | Yes, since the branch after 6.0.0 | x = 0.25, 0.75; y = 0.2, 0.4, 0.6, 0.8 (derived from [CustomGlyphRasterizer.ts L150-L190][xt-braille]); radius `min(W/8, 0.1H)` | `terminal.integrated.customGlyphs`, default true, GPU acceleration required ([terminalConfiguration.ts L586-L598][vsc-glyphs]) |
| xterm.js 5.5.0 and 6.0.0 | No: `CustomGlyphs.ts` has no braille match ([5.5.0][xt-55], [6.0.0][xt-60]) | Font-defined | |
| Windows Terminal | No: built-ins cover box drawing, block elements, Powerline and Legacy Computing ([BuiltinGlyphs.cpp L1785-L1788][wt-builtin]); no `2800` in the file | Font-defined | `builtinGlyphs` ([MTSMSettings.h L140][wt-setting]) |
| kitty | Yes, font independent ([changelog L3727][kitty-cl1]); even spacing ([L2939][kitty-cl2]) | Four equal slots per cell height, two per width ([decorations.c L83-L100, L1934-L1976][kitty-braille]) | |
| WezTerm | Yes, square dots ([customglyph.rs L5401-L5418][wez-braille]) | Dot area W/2 by H/4, dots centered | `custom_block_glyphs`, default true ([docs][wez-cbg]) |
| Ghostty | Yes, sprite ([braille.zig L52-L135][gh-braille]) | Pitch ≈ W/2 and H/4, margins half a spacing | |
| Alacritty | No: built-ins stop at U+259F and a few Legacy Computing ranges ([builtin_font.rs L31][alac-builtin]) | Font-defined | `builtin_box_drawing` ([man page L286-L292][alac-man]) |

Font-defined geometry, from font sources:

| Font | Braille glyphs | Dot centers (fraction of advance W, em H) |
|---|---|---|
| Cascadia Code | Yes ([dots12345678-braille.glif][cascadia-glif]) | Advance 1200: x = 350, 850 (0.29, 0.71); y = 1290, 853, 417, -20 (pitch 437 of 2048, cell-boundary step 738); square 300-unit dots. Cell height depends on the metric table: 2380 units from hhea, 2706 from Win metrics ([build.py L127-L136][cascadia-build]) |
| DejaVu Sans | Yes: advance 1500, 300-unit square dots at x = 450, 1050 and y = 1450, 883, 317, -250 ([DejaVuSans.sfd L170317-L170331, L224469-L224482][dejavu-sans]) | Pitch 600 horizontal, 567 vertical |
| DejaVu Sans Mono | Entries exist with no outlines and width 2048 ([DejaVuSansMono.sfd L95380-L95385][dejavu-mono]) | None; the glyph falls to another font (inferred) |
| Consolas to Segoe UI Symbol fallback | Not open source | 0.16, 0.39, 0.61, 0.84 of cell height and 0.25, 0.75 of width, as measured by the maintainer (not independently verified) |
| JetBrains Mono, Menlo, SF Mono | Unverified: no braille match in the JetBrains Mono repository ([repo][jb]); Menlo and SF Mono are not open |

Derived consequences:

- Average vertical dot pitch is H/4 in every renderer (four dots per cell height), so a square dot lattice on average needs cell aspect 2.0. The horizontal pitch is W/2 where the terminal draws the glyph; fonts such as Cascadia (0.42 W) and DejaVu Sans (0.40 W) narrow it.
- Within a cell, xterm.js custom glyphs place rows at 0.2H steps and cross the boundary in a 0.4H step; deviation from a uniform H/4 lattice is +0.075H, +0.025H, -0.025H, -0.075H, a maximum of 0.3 dot pitch. The measured Segoe fallback deviates by about 0.14 dot pitch (+0.035H to -0.035H).
- Kitty, Ghostty and WezTerm place rows on the uniform lattice, so the maintainer's grid-fit holds exactly there; on VS Code and Windows Terminal it holds to within the deviations above.
- The maintainer's VS Code 1.141 screenshots match the custom-glyph geometry, not the font fallback: dot rows step about 0.20 of the cell height within a cell and about 0.39 across the row boundary (22 and 42 px of a 108 px cell, measured from an enlarged crop). This suggests that release already draws braille itself; it is an observation, not a release-note citation.
- At 100% display scaling and 14 px text, a 1 px dot in any of these renderers is already at the pixel floor; the maintainer's observed stripe blur is rasterization of sub-pixel dots (consistent with the sizes above, not separately sourced).

## 4. Downsampling line art to braille

- Hinting is the established principle for fitting thin features to a coarse grid: outlines are moved so that stem weights and distances stay regular ([Microsoft TrueType hinting][ms-hint]; purpose list "Preserve regularity of locations and distances ... Preserve proportions" in [Fixing rasterization issues][ms-fix]). FreeType's light mode snaps only vertically, which matches the maintainer's vertical-only warp ([FreeType text rendering][ft-render]).
- Microsoft's hinting text states a plain rounding decision "can significantly impair the quality of type at low resolutions" for binary pixels ([TrueType hinting][ms-hint]); this describes the uneven bar thickness the prototype saw before grid-fitting.
- Area averaging then a 50% cut is the maintainer's measured method; no surveyed tool documents an equivalent threshold for braille. Chafa's own `--threshold` applies to alpha only ([chicle-options.c L316][chafa-thresh]).
- Dithering applies where the source has tonal range and the output has few levels. Chafa lists it as an option that does nothing at 24-bit color and defaults it off for symbols ([chicle-options.c L304-L306][chafa-dither]). A two-level mask has no tone to preserve (inference).
- Point sampling takes one source pixel per dot and drops 6 px strokes at 11.25 px pitch when the sampling pitch is 3 px or more; area averaging keeps them (arithmetic on the supplied logo geometry, not a source claim).

## 5. Color

- A braille cell holds one foreground color; chafa also picks a background per cell unless `--fg-only` ([chicle-options.c L326-L327][chafa-fgonly]). The prototype's rule (prompt wins in a shared cell) is a chosen tie-break; no tool in the survey documents one.
- Rich's `color_system` accepts `None`, `auto`, `standard`, `256`, `truecolor`, `windows`; with auto-detection it converts colors when the terminal needs it ([Rich console docs][rich-console]). Detection reads `COLORTERM` for truecolor and the `TERM` suffix otherwise on POSIX, and Windows console features on Windows ([console.py L789-L812][rich-detect]).
- Rich's style docs state that unavailable colors map to the closest available one, and that `default` resets to the terminal's managed color ([Rich style docs][rich-style]).
- Contrast of #40B4E5 by the WCAG formula (computed here): 8.88:1 on black, 7.05:1 on #1E1E1E, 2.37:1 on white, 2.13:1 on #F3F3F3. WCAG 1.4.11 requires 3:1 for informative graphics and exempts decorative ones ([Understanding 1.4.11][wcag-1411]); the banner is decorative, so the light-theme ratio is a design note, not a violation.
- OSC 10/11 default-color queries exist in chafa's probe ([chafa-term.c L983-L984][chafa-probe]); they share the round-trip risk from Q2, and `default` covers the prompt without them.

## 6. Accessibility and conventions

| Topic | Finding | Source |
|---|---|---|
| `NO_COLOR` | When present and not an empty string it prevents the addition of ANSI color; it governs color only | [no-color.org][nocolor] |
| Rich and `NO_COLOR` | Rich disables color and keeps bold and underline; `NO_COLOR` takes precedence over `FORCE_COLOR` | [Rich console docs][rich-console], [console.py L725-L729][rich-nocolor] |
| `FORCE_COLOR` | Present and non-empty forces ANSI color | [force-color.org][forcecolor] |
| `CLICOLOR` / `CLICOLOR_FORCE` | Marked deprecated by its own page in favor of the two above | [bixense.com/clicolors][clicolor] |
| `TERM=dumb` | Rich disables color/style and cursor-movement features for `dumb` and `unknown` | [Rich console docs][rich-console], [console.py L979-L988][rich-tty] |
| clig.dev | Disable color when not a TTY, when `NO_COLOR` is non-empty, or when `TERM=dumb`; no animations off a TTY. Its ASCII-art line argues for information density, not branding banners | [clig.dev Output][clig] |
| NVDA | The English symbol dictionary names each braille cell ("braille 1 2 3") and gives no level, which the loader sets to `all` ([symbols.dic L374-L383][nvda-sym], [characterProcessing.py L530-L531][nvda-lvl]); the default symbol level is 100 = `some` ([configSpec.py L37-L38][nvda-cfg], [L159-L163][nvda-enum]), so cells stay silent by default and are spoken at level `all` or when read by character | NVDA source |
| JAWS, VoiceOver, Narrator | No vendor documentation found | Unverified |
| Terminal text exposure | Windows Terminal exposes its text buffer to screen readers through UI Automation (secondary report only; official page not located) | Unverified |

Design consequences:

- Print the banner only when the console is an interactive, non-dumb terminal; a piped `--help` stays plain.
- Provide a project-specific opt-out environment variable; no standard defines one for decorative banners (proposal).
- Put the program name as real text beside the logo so a screen reader user hears the name while the dot grid stays silent under NVDA's defaults.

## Decision inputs

| Parameter | Value | Source | Confidence |
|---|---|---|---|
| Cell aspect default | 2.25 | Geometric midpoint of 2.0 and 2.57: maintainer's xterm.js measurements, chafa default 2.0, Cascadia hhea 1.98 and Win 2.26 ([build.py L127-L136][cascadia-build]) | Medium: depends on the user's font |
| Aspect override | Environment variable and, if added, a flag | Chafa `--font-ratio` ([L255-L256][chafa-help]) | High |
| Detection order | override, then POSIX `TIOCGWINSZ` with `xpixel >= 2*cols` and `ypixel >= 4*rows`, then default | [timg term-query.cc L380-L400][timg-query] | Medium: VS Code reports rounded CSS pixels |
| Runtime query (`CSI 16t`) | Omit | Q2 cost and Windows Terminal virtual 10x20 | High that WT is virtual; medium on the overall call |
| Threshold | 50% area coverage on box-averaged alpha | Maintainer's prototype | Medium: no surveyed source |
| Dithering | None | [chafa default for symbols][chafa-dither] | Medium |
| Grid-fit | Vertical piecewise-linear warp to equal bar thickness and pitch | [MS hinting][ms-hint], [FreeType light mode][ft-render] | Medium |
| Lattice assumption | Uniform exact on kitty, Ghostty, WezTerm; up to 0.3 dot error on xterm.js custom glyphs | [Q3](#3-who-draws-the-dots) derivation | Medium |
| Library | None at runtime; optional baked masks | Q1 | Medium-high |
| Color | Truecolor blue, prompt `default`, Rich downgrade | [Rich docs][rich-console], [style docs][rich-style] | High |
| Gates | `is_terminal` and not `is_dumb_terminal`; top-level `--help`; project opt-out | [console.py L931-L988][rich-tty], [clig.dev][clig] | High for TTY and dumb; opt-out is a proposal |
| `NO_COLOR` | Drop color, keep the shape | [no-color.org][nocolor] | High |

## Unverified or open

- Which VS Code release bundles the xterm.js braille custom glyphs and which first enabled `getCellSizePixels`; `main` contains both, xterm.js 5.5.0 and 6.0.0 lack braille, and the npm `beta` tag is 6.1.0-beta.304 while `latest` is 6.0.0 ([npm registry][npm-xterm]).
- Whether ConPTY forwards a child's `CSI 16t` to the host terminal or answers it itself; only the shared `AdaptDispatch` behavior was read.
- iTerm2 XTWINOPS support, Ghostty and WezTerm behavior on the maintainer's machines, and macOS terminals' braille geometry (Menlo, SF Mono).
- JAWS, VoiceOver and Narrator speech for U+2800-28FF; Windows Terminal's UI Automation exposure of braille text.
- Whether the first `resize` after spawn reaches node-pty before a short-lived command such as `--help` reads `TIOCGWINSZ`.
- The `allowWindowOps` default in xterm; plotext's braille sampling code (`_kernel/cpp`) and color handling were not read.
- The 13% distortion bound assumes the observed 2.0-2.57 range holds; fonts with other metrics (for example line-height settings) fall outside it.
- Contrast of the 2.37:1 light-theme blue was computed here from the WCAG formula, not taken from a source table.

## Sources

Every source link pins a commit, tag or published page; code line numbers are those of files read on 2026-10-09. Rich lines refer to its `console.py`, VS Code files to the `main` branch on that date.

[pypi-chafa]: https://pypi.org/project/chafa.py/#files
[drawille-map]: https://github.com/asciimoo/drawille/blob/0d8dbea4c6ed698bc1443c5cc7288cbdf884f8e5/drawille.py#L43-L49
[drawille-lic]: https://github.com/asciimoo/drawille/blob/0d8dbea4c6ed698bc1443c5cc7288cbdf884f8e5/setup.py#L9
[drawille-set]: https://github.com/asciimoo/drawille/blob/0d8dbea4c6ed698bc1443c5cc7288cbdf884f8e5/drawille.py#L116-L129
[chafa-defaults]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/tools/chafa/chicle-options.c#L2056-L2057
[chafa-help]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/tools/chafa/chicle-options.c#L255-L256
[chafa-derive]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/tools/chafa/chicle-options.c#L2210-L2233
[chafa-probe]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/chafa/chafa-term.c#L971-L1040
[chafa-probe-default]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/tools/chafa/chicle-options.h#L65
[chafa-braille]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/chafa/internal/chafa-symbols.c#L236-L276
[chafa-cands]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/chafa/chafa-canvas.c#L51
[chafa-find]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/chafa/chafa-symbol-map.c#L1189
[chafa-dither]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/tools/chafa/chicle-options.c#L304-L306
[chafa-thresh]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/tools/chafa/chicle-options.c#L316
[chafa-fgonly]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/tools/chafa/chicle-options.c#L326-L327
[chafa-readme]: https://github.com/hpjansson/chafa/blob/be73375f2049a373287b4dac9f2b41057d12bb2a/README.md#L21
[chafapy-lic]: https://github.com/GuardKenzie/chafa.py/blob/ddad0c23ce6ab2c5f8e9fa3ee4f9528ab8e384e1/pyproject.toml#L8
[chafapy-cell]: https://github.com/GuardKenzie/chafa.py/blob/ddad0c23ce6ab2c5f8e9fa3ee4f9528ab8e384e1/src/chafa/canvas_config.py#L251-L270
[timg-lic]: https://github.com/hzeller/timg/blob/a40148448f2bb95c97cf8515bff4d857a8e481b6/LICENSE
[timg-blocks]: https://github.com/hzeller/timg/blob/a40148448f2bb95c97cf8515bff4d857a8e481b6/src/unicode-block-canvas.cc#L84-L87
[timg-query]: https://github.com/hzeller/timg/blob/a40148448f2bb95c97cf8515bff4d857a8e481b6/src/term-query.cc#L380-L400
[timg-stretch]: https://github.com/hzeller/timg/blob/a40148448f2bb95c97cf8515bff4d857a8e481b6/src/timg.cc#L822-L828
[timg-verbose]: https://github.com/hzeller/timg/blob/a40148448f2bb95c97cf8515bff4d857a8e481b6/src/timg.cc#L1000-L1015
[viu-lic]: https://github.com/atanunq/viu/blob/5733be5f8b18c54495123725e7f13cc5ec23ee68/LICENSE-MIT
[viuer-lic]: https://github.com/atanunq/viuer/blob/ed329e5c01d0aa0f65eae25fdb34e8cb87e5eac5/LICENSE
[viuer-resize]: https://github.com/atanunq/viuer/blob/ed329e5c01d0aa0f65eae25fdb34e8cb87e5eac5/src/printer/mod.rs#L126-L137
[ti-lic]: https://github.com/AnonymouX47/term-image/blob/a40a12bb0a12944b7d7a182e93f1caad4261693a/pyproject.toml#L21
[termimage-cell]: https://github.com/AnonymouX47/term-image/blob/a40a12bb0a12944b7d7a182e93f1caad4261693a/src/term_image/utils.py#L404-L473
[termimage-ratio]: https://github.com/AnonymouX47/term-image/blob/a40a12bb0a12944b7d7a182e93f1caad4261693a/src/term_image/__init__.py#L146-L152
[termimage-fcntl]: https://github.com/AnonymouX47/term-image/blob/a40a12bb0a12944b7d7a182e93f1caad4261693a/src/term_image/utils.py#L48
[termimage-faq]: https://github.com/AnonymouX47/term-image/blob/a40a12bb0a12944b7d7a182e93f1caad4261693a/docs/source/faqs.rst#L9-L16
[textimg-lic]: https://github.com/Textualize/textual-image/blob/26e8f34c3e396b1fd1eba1c0928932d6632e4193/pyproject.toml#L38
[ti-probe]: https://github.com/Textualize/textual-image/blob/26e8f34c3e396b1fd1eba1c0928932d6632e4193/textual_image/_terminal.py#L57-L132
[ti-win]: https://github.com/Textualize/textual-image/blob/26e8f34c3e396b1fd1eba1c0928932d6632e4193/textual_image/_win32.py#L21-L55
[richpix-lic]: https://github.com/darrenburns/rich-pixels/blob/a0745ebc/LICENSE
[richpix]: https://github.com/darrenburns/rich-pixels/blob/a0745ebc/rich_pixels/_renderer.py#L84-L123
[richpix-resize]: https://github.com/darrenburns/rich-pixels/blob/a0745ebc/rich_pixels/_renderer.py#L42-L43
[plotext-lic]: https://github.com/piccolomo/plotext/blob/e51c92a/setup.py#L50
[plotext-marker]: https://github.com/piccolomo/plotext/blob/e51c92a/docs/source/marker.rst#L60-L72
[btop-lic]: https://github.com/aristocratos/btop/blob/d3389d74e88644c50907e84314c3c7c973ba5be9/LICENSE
[btop-sym]: https://github.com/aristocratos/btop/blob/d3389d74e88644c50907e84314c3c7c973ba5be9/src/btop_draw.cpp#L89-L103
[btop-clamp]: https://github.com/aristocratos/btop/blob/d3389d74e88644c50907e84314c3c7c973ba5be9/src/btop_draw.cpp#L405
[btop-grad]: https://github.com/aristocratos/btop/blob/d3389d74e88644c50907e84314c3c7c973ba5be9/src/btop_draw.cpp#L465
[xt-report]: https://github.com/xtermjs/xterm.js/blob/c58ea3637f3968e0e6e79cd92cf9aace7ef89ee2/src/browser/CoreBrowserTerminal.ts#L1135-L1150
[xt-opts]: https://github.com/xtermjs/xterm.js/blob/c58ea3637f3968e0e6e79cd92cf9aace7ef89ee2/src/common/services/OptionsService.ts#L53
[xt-braille]: https://github.com/xtermjs/xterm.js/blob/c58ea3637f3968e0e6e79cd92cf9aace7ef89ee2/addons/addon-webgl/src/customGlyphs/CustomGlyphRasterizer.ts#L150-L190
[xt-55]: https://github.com/xtermjs/xterm.js/blob/5.5.0/src/browser/renderer/shared/CustomGlyphs.ts
[xt-60]: https://github.com/xtermjs/xterm.js/blob/6.0.0/addons/addon-webgl/src/CustomGlyphs.ts
[npm-xterm]: https://registry.npmjs.org/@xterm/xterm
[vsc-xterm]: https://github.com/microsoft/vscode/blob/7d773606dab4b5f48df569a992cc06b5e46c833f/src/vs/workbench/contrib/terminal/browser/xterm/xtermTerminal.ts#L285-L289
[vsc-glyphs]: https://github.com/microsoft/vscode/blob/7d773606dab4b5f48df569a992cc06b5e46c833f/src/vs/workbench/contrib/terminal/common/terminalConfiguration.ts#L586-L598
[vsc-px]: https://github.com/microsoft/vscode/blob/7d773606dab4b5f48df569a992cc06b5e46c833f/src/vs/workbench/contrib/terminal/browser/terminalInstance.ts#L2107-L2110
[vsc-resize]: https://github.com/microsoft/vscode/blob/7d773606dab4b5f48df569a992cc06b5e46c833f/src/vs/platform/terminal/node/terminalProcess.ts#L555-L562
[nodepty-spawn]: https://github.com/microsoft/node-pty/blob/d182c6079fc31bab364c1754ee0dca103cd0a7bc/src/unix/pty.cc#L339-L342
[ms-cpc]: https://learn.microsoft.com/en-us/windows/console/createpseudoconsole
[ms-font]: https://learn.microsoft.com/windows/console/getcurrentconsolefontex
[wt-dispatch]: https://github.com/microsoft/terminal/blob/6676c6f938f7e98ad680f0cecedd3bafb6529734/src/terminal/adapter/adaptDispatch.cpp#L3509-L3522
[wt-sixel]: https://github.com/microsoft/terminal/blob/6676c6f938f7e98ad680f0cecedd3bafb6529734/src/terminal/adapter/SixelParser.cpp#L20-L29
[wt-core]: https://github.com/microsoft/terminal/blob/6676c6f938f7e98ad680f0cecedd3bafb6529734/src/cascadia/TerminalCore/Terminal.cpp#L55
[wt-builtin]: https://github.com/microsoft/terminal/blob/6676c6f938f7e98ad680f0cecedd3bafb6529734/src/renderer/atlas/BuiltinGlyphs.cpp#L1785-L1788
[wt-setting]: https://github.com/microsoft/terminal/blob/6676c6f938f7e98ad680f0cecedd3bafb6529734/src/cascadia/TerminalSettingsModel/MTSMSettings.h#L140
[kitty-pty]: https://github.com/kovidgoyal/kitty/blob/851cb804ff37fb5fed50ed9d32410274bc0f9651/kitty/child-monitor.c#L705-L708
[kitty-report]: https://github.com/kovidgoyal/kitty/blob/851cb804ff37fb5fed50ed9d32410274bc0f9651/kitty/screen.c#L3224-L3256
[kitty-braille]: https://github.com/kovidgoyal/kitty/blob/851cb804ff37fb5fed50ed9d32410274bc0f9651/kitty/decorations.c#L1934-L1976
[kitty-cl1]: https://github.com/kovidgoyal/kitty/blob/851cb804ff37fb5fed50ed9d32410274bc0f9651/docs/changelog.rst#L3727
[kitty-cl2]: https://github.com/kovidgoyal/kitty/blob/851cb804ff37fb5fed50ed9d32410274bc0f9651/docs/changelog.rst#L2939
[wez-pty]: https://github.com/wezterm/wezterm/blob/372548295b0b25c9a5400f0ea56f0e89f47e0524/pty/src/unix.rs#L29
[wez-16t]: https://github.com/wezterm/wezterm/blob/372548295b0b25c9a5400f0ea56f0e89f47e0524/term/src/terminalstate/mod.rs#L2155-L2162
[wez-iterm]: https://github.com/wezterm/wezterm/blob/372548295b0b25c9a5400f0ea56f0e89f47e0524/term/src/terminalstate/performer.rs#L819
[wez-braille]: https://github.com/wezterm/wezterm/blob/372548295b0b25c9a5400f0ea56f0e89f47e0524/wezterm-gui/src/customglyph.rs#L5401-L5418
[wez-cbg]: https://github.com/wezterm/wezterm/blob/372548295b0b25c9a5400f0ea56f0e89f47e0524/docs/config/lua/config/custom_block_glyphs.md
[gh-pty]: https://github.com/ghostty-org/ghostty/blob/246f702876b924a1cb7cade1e99274d1470302fc/src/termio/Exec.zig#L903-L909
[gh-report]: https://github.com/ghostty-org/ghostty/blob/246f702876b924a1cb7cade1e99274d1470302fc/src/terminal/size_report.zig#L5-L15
[gh-2048]: https://github.com/ghostty-org/ghostty/blob/246f702876b924a1cb7cade1e99274d1470302fc/src/terminal/modes.zig#L386
[gh-braille]: https://github.com/ghostty-org/ghostty/blob/246f702876b924a1cb7cade1e99274d1470302fc/src/font/sprite/draw/braille.zig#L52-L135
[alac-pty]: https://github.com/alacritty/alacritty/blob/29dc55375da817d53540f4caefbe708703c57b07/alacritty_terminal/src/tty/unix.rs#L433-L435
[alac-report]: https://github.com/alacritty/alacritty/blob/29dc55375da817d53540f4caefbe708703c57b07/alacritty_terminal/src/term/mod.rs#L2259-L2275
[alac-builtin]: https://github.com/alacritty/alacritty/blob/29dc55375da817d53540f4caefbe708703c57b07/alacritty/src/renderer/text/builtin_font.rs#L31
[alac-man]: https://github.com/alacritty/alacritty/blob/29dc55375da817d53540f4caefbe708703c57b07/extra/man/alacritty.5.scd#L286-L292
[iterm-docs]: https://iterm2.com/documentation-escape-codes.html
[man-winsz]: https://man7.org/linux/man-pages/man2/TIOCGWINSZ.2const.html
[ctlseqs]: https://invisible-island.net/xterm/ctlseqs/ctlseqs.html
[py-size]: https://docs.python.org/3/library/os.html#os.get_terminal_size
[cascadia-glif]: https://github.com/microsoft/cascadia-code/blob/56bcca3f2c1e4cb19458954f0e2bb4635960df91/sources/CascadiaCode-Regular.ufo/glyphs/dots12345678-braille.glif
[cascadia-build]: https://github.com/microsoft/cascadia-code/blob/56bcca3f2c1e4cb19458954f0e2bb4635960df91/build.py#L127-L136
[dejavu-sans]: https://github.com/dejavu-fonts/dejavu-fonts/blob/9b5d1b2ffeec20c7b46aa89c0223d783c02762cf/src/DejaVuSans.sfd#L170317-L170331
[dejavu-mono]: https://github.com/dejavu-fonts/dejavu-fonts/blob/9b5d1b2ffeec20c7b46aa89c0223d783c02762cf/src/DejaVuSansMono.sfd#L95380-L95385
[jb]: https://github.com/JetBrains/JetBrainsMono/tree/19371302b95d218af43299bce79ddbddd0bc364d
[ms-hint]: https://learn.microsoft.com/typography/truetype/hinting
[ms-fix]: https://learn.microsoft.com/typography/truetype/fixing-rasterization-issues
[ft-render]: https://freetype.org/freetype2/docs/hinting/text-rendering-general.html
[rich-console]: https://rich.readthedocs.io/en/stable/console.html
[rich-style]: https://rich.readthedocs.io/en/stable/style.html
[rich-detect]: https://github.com/Textualize/rich/blob/9d8f9a372cc5916fd4781fec207ced7ddac2f08f/rich/console.py#L789-L812
[rich-tty]: https://github.com/Textualize/rich/blob/9d8f9a372cc5916fd4781fec207ced7ddac2f08f/rich/console.py#L931-L988
[rich-nocolor]: https://github.com/Textualize/rich/blob/9d8f9a372cc5916fd4781fec207ced7ddac2f08f/rich/console.py#L725-L729
[wcag-1411]: https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html
[nocolor]: https://no-color.org/
[forcecolor]: https://force-color.org/
[clicolor]: https://bixense.com/clicolors/
[clig]: https://clig.dev/#output
[nvda-sym]: https://github.com/nvaccess/nvda/blob/732d1ce2f0f051da3ef1e6a6247c64cf04596337/source/locale/en/symbols.dic#L374-L383
[nvda-lvl]: https://github.com/nvaccess/nvda/blob/732d1ce2f0f051da3ef1e6a6247c64cf04596337/source/characterProcessing.py#L530-L531
[nvda-cfg]: https://github.com/nvaccess/nvda/blob/732d1ce2f0f051da3ef1e6a6247c64cf04596337/source/config/configSpec.py#L37-L38
[nvda-enum]: https://github.com/nvaccess/nvda/blob/732d1ce2f0f051da3ef1e6a6247c64cf04596337/source/characterProcessing.py#L159-L163
