# Hopamine brand fonts — web builds

WOFF2 subsets of the six supplied TTF masters, for the Green Tech Futures
registration page. Masters are **not** committed — this repo is public and
these are licensed commercial faces. Keep them somewhere private;
`build_fonts.py` regenerates every file below from them.

## Files

| File | Role | Coverage | Features kept | Size |
|---|---|---|---|---|
| `Bootzy.woff2` | T1 display | Basic Latin + punct | `kern` `calt` | 89.5 KB |
| `Bootzy-lean.woff2` | T1, caps-only alt | uppercase + punct | `kern` `calt` | 57.1 KB |
| `Bootzy-min.woff2` | T1, no-calt alt | Basic Latin + punct | `kern` | 27.8 KB |
| `AppleGaramond.woff2` | reading tier, regular | Latin-1 | legacy `kern` | 40.3 KB |
| `AppleGaramondBold.woff2` | reading tier, real bold | Latin-1 | legacy `kern` | 40.1 KB |
| `AppleGaramondLight.woff2` | reading tier, light | Latin-1 | legacy `kern` | 40.5 KB |
| `BillaMount.woff2` | cursive overlay | Basic Latin + punct | `kern` | 53.1 KB |
| `Glamour.woff2` | bilingual cursive | Latin-1 | `kern` `liga` | 67.6 KB |

The four the page already references are Bootzy, the two Garamonds, and
BillaMount — 223 KB together. Glamour and Garamond Light are extra.

All eight were loaded and rendered in Chromium before committing.

```css
@font-face { font-family:'Bootzy'; src:url('fonts/Bootzy.woff2') format('woff2');
             font-weight:400; font-display:swap }
@font-face { font-family:'AppleGaramond'; src:url('fonts/AppleGaramond.woff2') format('woff2');
             font-weight:400; font-display:swap }
@font-face { font-family:'AppleGaramond'; src:url('fonts/AppleGaramondBold.woff2') format('woff2');
             font-weight:700; font-display:swap }
@font-face { font-family:'AppleGaramond'; src:url('fonts/AppleGaramondLight.woff2') format('woff2');
             font-weight:300; font-display:swap }
@font-face { font-family:'BillaMount'; src:url('fonts/BillaMount.woff2') format('woff2');
             font-weight:400; font-display:swap }
@font-face { font-family:'Glamour'; src:url('fonts/Glamour.woff2') format('woff2');
             font-weight:400; font-display:swap }
```

Garamond Light ships as its own master named `Apple Garamond Light`, not as a
weight axis. Declaring it at `font-weight:300` under the shared `AppleGaramond`
family, as above, is what makes `font-weight:300` select it.

## Bootzy: why `calt` is worth 60 KB

Bootzy carries a 472-rule contextual-alternates system that exists for one
purpose — repeated letters. A second identical letter substitutes to `.ss2`, a
third to `.SS3`. `GREEN`, `SEEDING`, `APPLY` all hit it.

That is the typeface's own answer to the `I`-collision problem in §1.3 of the
visual language. Verified in Chromium at the guide's §1.2 tracking of −5.5%:
with `calt` the doubled pairs stay distinct, without it they collide into
clones. Retaining the feature pulls in 160 alternate glyphs, which is the
entire difference between `Bootzy-min.woff2` (27.8 KB) and `Bootzy.woff2`
(89.5 KB).

Two consequences:

- The **−2.0% `--track-t1` override can go back to the spec'd −5.5%**. It was
  set while Bootzy wasn't loading at all, so it was compensating for a fallback.
- The **per-pair `I` kerning solver in the page JS may now double-correct**,
  since the font already handles those collisions. Test it against a
  doubled-letter headline before keeping both.

## Apple Garamond: kerning is in the legacy table

The three Garamonds have **no GPOS at all**. Their kerning — 534 / 621 / 626
pairs — lives in the legacy TrueType `kern` table, which survives subsetting
(530 / 609 / 620 pairs retained) and which Chromium does apply: `AV AW To Ta
We Yo P.` measures 1466.6px kerned against 1578.2px with the table stripped,
a 7% difference.

Worth knowing because stripping that table is a common and silent subsetting
default. If the reading tier ever looks loose after a rebuild, check `kern`
survived.

The three weights form an even ramp — measured ink mass 2274 / 3176 / 4450,
each step 1.40×. Light is a real third weight, not a near-duplicate.

## Per-face caveats

**Glamour has no `Ç` or `ç`.** It cannot set *Français*. For a face carrying
the bilingual cursive role that is a real limitation — check any French string
before setting it in Glamour. It also has **no straight `"` or `'`**, only
curly, so use typographic quotes there.

**Billa Mount has zero accented glyphs** (0/25 tested), confirming the earlier
English-only finding. Any accented character in BillaMount text drops to a
fallback face mid-word.

**Bootzy is missing** `*` `~` `…` `•` `→` `←` `°` `×` `·` `«` `»` `′`. Ellipsis
and arrows are the realistic risks — write `...` rather than `…`, and set
arrows in another tier.

`U+00A0` (non-breaking space) is absent from several masters' cmaps; the build
maps it onto the space glyph so `&nbsp;` doesn't drop out of the typeface.

Opt-in stylistic sets were dropped: Billa Mount's `ss07` `ss09` `ss12` and
Glamour's `ss01`–`ss28`. Nothing in CSS selects them, and they carry a large
alternate-glyph payload. If the design wants Glamour's swashes, rebuild with
those tags added to `KEEP` in `build_fonts.py`.

No italic was supplied for any face. Italic body copy will be synthesised by
the browser (obliqued) unless the design avoids it.

## Rebuild

```sh
pip install 'fonttools[woff]' brotli
python3 build_fonts.py <masters-dir> <output-dir>
```

Once `index.html` is settled, these can be cut much smaller by subsetting to
exactly the glyphs the page renders:

```sh
pyftsubset BillaMount.ttf --text="$(sed 's/<[^>]*>//g' ../index.html | tr -d '\n')" \
  --flavor=woff2 --layout-features='kern' --output-file=BillaMount.woff2
```

That is how the earlier 15 KB BillaMount and 29 KB Bootzy builds were made.
The builds here are deliberately page-independent so copy edits can't break
them.
