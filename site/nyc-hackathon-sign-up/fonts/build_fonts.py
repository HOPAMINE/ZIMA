"""Convert the Hopamine brand TTF masters into web-ready WOFF2 subsets.

Run from a directory containing the .ttf masters, or pass their directory as
argv[1]; WOFF2s are written to argv[2] (default: cwd).

Coverage is Basic Latin + typographic punctuation + Latin-1/French accents,
intersected with what each master actually contains. Default-on OpenType
features (kern, calt, liga, ccmp, rlig) are retained; opt-in stylistic sets
(ss01..ss28, salt, aalt) are dropped, since nothing selects them in CSS and
they carry a large alternate-glyph payload. Bootzy's calt is the exception
that matters: see README.

Apple Garamond and Glamour have no GPOS kern feature — their kerning lives in
the legacy `kern` table, which the subsetter preserves. Verified post-build.
"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter, Options

BASIC  = list(range(0x20, 0x7F))
PUNCT  = [0x00A0, 0x2018, 0x2019, 0x201C, 0x201D, 0x201A, 0x201E, 0x2013, 0x2014,
          0x2026, 0x2022, 0x00B7, 0x00A9, 0x00AE, 0x2122, 0x00B0, 0x00D7,
          0x00A2, 0x00A3, 0x00A5, 0x20AC, 0x00AB, 0x00BB, 0x2039, 0x203A,
          0x00BC, 0x00BD, 0x00BE, 0x2032, 0x2033, 0x00A7, 0x00B6, 0x2020]
LATIN1 = list(range(0x00C0, 0x0100)) + [0x0152, 0x0153, 0x0178, 0x00A1, 0x00BF]
UPPER  = list(range(0x20, 0x40)) + list(range(0x41, 0x5B)) + [0x5B, 0x5D, 0x5F]
KEEP   = ['kern', 'calt', 'liga', 'clig', 'ccmp', 'rlig', 'mark', 'mkmk']

BUILDS = [
    # master,                  output,                    coverage,              features
    ('BootzyTM.ttf',           'Bootzy.woff2',            BASIC + PUNCT,         KEEP),
    ('BootzyTM.ttf',           'Bootzy-lean.woff2',       UPPER + PUNCT,         KEEP),
    ('BootzyTM.ttf',           'Bootzy-min.woff2',        BASIC + PUNCT,         ['kern']),
    ('AppleGaramond.ttf',      'AppleGaramond.woff2',     BASIC+PUNCT+LATIN1,    KEEP),
    ('AppleGaramondBold.ttf',  'AppleGaramondBold.woff2', BASIC+PUNCT+LATIN1,    KEEP),
    ('AppleGaramondLight.ttf', 'AppleGaramondLight.woff2',BASIC+PUNCT+LATIN1,    KEEP),
    ('BillaMount.ttf',         'BillaMount.woff2',        BASIC + PUNCT,         KEEP),
    ('Glamour.ttf',            'Glamour.woff2',           BASIC+PUNCT+LATIN1,    KEEP),
]

def build(src, out, unicodes, features):
    f = TTFont(src)
    # U+00A0 is absent from several masters' cmaps; point it at the space glyph
    # so &nbsp; doesn't drop the run out of the typeface into a system fallback.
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
    r = TTFont(out)
    legacy = sum(len(st.kernTable) for st in r['kern'].kernTables) if 'kern' in r else 0
    return len(keep), r['maxp'].numGlyphs, os.path.getsize(out), legacy

if __name__ == '__main__':
    srcdir = sys.argv[1] if len(sys.argv) > 1 else '.'
    outdir = sys.argv[2] if len(sys.argv) > 2 else '.'
    os.makedirs(outdir, exist_ok=True)
    print(f"{'file':26} {'cp':>4} {'glyphs':>7} {'size':>9} {'legacy kern':>12}")
    for src, out, ucs, feats in BUILDS:
        p = os.path.join(srcdir, src)
        if not os.path.exists(p):
            print(f"{out:26} -- master missing, skipped"); continue
        cp, gl, sz, lk = build(p, os.path.join(outdir, out), ucs, feats)
        print(f"{out:26} {cp:4} {gl:7} {sz/1024:8.1f}K {lk:12}")
