# Bootzy — web builds

Converted from the supplied `BootzyTM.ttf` master (Bootzy TM Regular, v1.000,
407 glyphs, 2048 upem). The master is **not** committed here — this repo is
public and the TTF is a licensed commercial face. Keep it somewhere private;
`build_fonts.py` regenerates everything below from it.

## Files

| File | Coverage | Features | Size |
|---|---|---|---|
| `Bootzy.woff2` | Basic Latin + typographic punctuation (106 cp) | `kern` `calt` | 88.8 KB |
| `Bootzy-lean.woff2` | Uppercase + punctuation only (73 cp) | `kern` `calt` | 56.4 KB |
| `Bootzy-min.woff2` | Basic Latin + punctuation (106 cp) | `kern` | 27.1 KB |

`Bootzy.woff2` is the default — drop-in for the `@font-face` rule already in
`index.html`. Use `Bootzy-lean.woff2` instead if the T1 display tier is
genuinely all-caps everywhere (saves 32 KB; rename it to `Bootzy.woff2`).

```css
@font-face {
  font-family: 'Bootzy';
  src: url('fonts/Bootzy.woff2') format('woff2');
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
```

## Why `calt` is worth 60 KB

Bootzy ships a 472-rule contextual-alternates system whose entire job is
repeated letters: a second identical letter substitutes to `.ss2`, a third to
`.SS3`. `GREEN`, `SEEDING`, `APPLY`, `II` all hit it.

That is the typeface's own answer to the `I`-collision problem in §1.3 of the
visual language. Verified in Chromium at the guide's §1.2 tracking of −5.5%:
with `calt` the doubled pairs stay distinct; with `kern` alone they collide
into clones. Keeping the feature is what pulls in the 160 alternate glyphs and
takes the file from 27 KB to 89 KB.

Two consequences worth acting on:

- The **−2.0% `--track-t1` override can go back to the spec'd −5.5%**, now that
  the real face (with `calt`) is the one loading. The override was set while
  Bootzy wasn't loading at all.
- The **per-pair `I` kerning solver in the page JS may now double-correct**,
  since the font is already handling the same collisions. Check it against a
  doubled-letter headline before keeping both.

## Glyphs the master does not have

Not a conversion loss — absent from the source font. Anything below renders in
a fallback face if it appears in Bootzy-tier text:

`*` `~` `…` `•` `→` `←` `°` `×` `·` `«` `»` `′`

`U+00A0` (non-breaking space) is also absent from the source cmap; the build
maps it onto the space glyph so `&nbsp;` doesn't drop out of the typeface.

Ellipsis and arrows are the realistic risks — write `...` rather than `…`, and
set arrows in a different tier.

## Still missing

`AppleGaramond.woff2`, `AppleGaramondBold.woff2`, `BillaMount.woff2` — masters
were never supplied to this session. `build_fonts.py` handles them unchanged
once the TTFs exist; only the coverage list needs revisiting per face.

## Rebuild

```sh
pip install 'fonttools[woff]' brotli
python3 build_fonts.py   # expects BootzyTM.ttf alongside it
```
