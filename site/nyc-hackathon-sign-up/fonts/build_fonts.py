"""Convert BootzyTM.ttf -> web-ready WOFF2 subsets.

Three builds, same source, differing only in glyph coverage / OpenType features:
  Bootzy.woff2      full Basic Latin + typographic punctuation, kern + calt
  Bootzy-lean.woff2 uppercase + punctuation only, kern + calt
  Bootzy-min.woff2  full Basic Latin + punctuation, kern only (no calt)

calt is Bootzy's repeated-letter rotation: a second identical letter swaps to
.ss2, a third to .SS3. Dropping it makes doubled letters render as identical
stamped clones. It costs ~60KB because it pulls in 160 alternate glyphs.
"""
import os
from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter, Options

SRC = 'BootzyTM.ttf'
BASIC  = list(range(0x20, 0x7F))
PUNCT  = [0xA0, 0x2018, 0x2019, 0x201C, 0x201D, 0x2013, 0x2014,
          0x00A9, 0x00AE, 0x2122, 0x00A2, 0x00A3, 0x00A5]
UPPER  = list(range(0x20, 0x40)) + list(range(0x41, 0x5B)) + [0x5B, 0x5D, 0x5F]

def build(unicodes, features, out):
    f = TTFont(SRC)
    # U+00A0 is absent from the source cmap; point it at the space glyph so
    # &nbsp; doesn't drop out of the typeface into a system fallback.
    space = f.getBestCmap().get(0x20)
    for t in f['cmap'].tables:
        if t.isUnicode() and space and 0xA0 not in t.cmap:
            t.cmap[0xA0] = space
    keep = sorted(set(unicodes) & set(f.getBestCmap()))
    o = Options()
    o.flavor = 'woff2'
    o.layout_features = features
    o.notdef_outline = False
    o.name_IDs = ['*']
    o.name_legacy = True
    s = Subsetter(options=o)
    s.populate(unicodes=keep)
    s.subset(f)
    f.flavorData = None
    f.save(out)
    return len(keep), f['maxp'].numGlyphs, os.path.getsize(out)

BUILDS = [
    ('Bootzy.woff2',      BASIC + PUNCT, ['kern', 'calt', 'ccmp']),
    ('Bootzy-lean.woff2', UPPER + PUNCT, ['kern', 'calt', 'ccmp']),
    ('Bootzy-min.woff2',  BASIC + PUNCT, ['kern']),
]
if __name__ == '__main__':
    for out, ucs, feats in BUILDS:
        cps, glyphs, size = build(ucs, feats, out)
        print(f"{out:20} {cps:3} codepoints  {glyphs:3} glyphs  {size/1024:6.1f} KB  [{'+'.join(feats)}]")
