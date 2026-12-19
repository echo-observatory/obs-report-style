"""Make Charter's vertical metrics agree on every platform: hhea (macOS), typo and win (Windows), FreeType (Linux)."""
import sys
from fontTools.ttLib import TTFont
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    f = TTFont(src)
    hhea, os2 = f["hhea"], f["OS/2"]
    asc, desc = os2.usWinAscent, os2.usWinDescent  # 980 and 236: the font's own extent
    hhea.ascent, hhea.descent, hhea.lineGap = asc, -desc, 0
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = asc, -desc, 0
    os2.fsSelection |= 1 << 7  # USE_TYPO_METRICS
    if os2.version < 4:
        os2.version = 4
    f.flavor = "woff2"
    f.save(dst)
    print(dst, hhea.ascent, hhea.descent, os2.sTypoAscender, os2.sTypoDescender, os2.usWinAscent, os2.usWinDescent)
