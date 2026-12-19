"""The shared style of the pipeline's HTML reports: a stylesheet with its fonts embedded, and a script.

A tool calls write_assets(report_folder / "assets") once per run, and puts head() in each page's <head>,
with the prefix that leads from the page to that folder.
"""

import base64
from importlib import metadata, resources
from pathlib import Path

VERSION = metadata.version("obs-report-style")
CSS_NAME = f"obs-report-{VERSION}.css"
JS_NAME = f"obs-report-{VERSION}.js"

_PACKAGE = resources.files(__name__)

# (family, style, weight, file, unicode-range or None)
_FONTS = [
    ("Report Serif", "normal", 400, "charter-regular.woff2", None),
    ("Report Serif", "italic", 400, "charter-italic.woff2", None),
    ("Report Serif", "normal", 700, "charter-bold.woff2", None),
    ("Report Serif", "italic", 700, "charter-bold-italic.woff2", None),
]
_INTER_LATIN = (
    "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
    "U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
)
_INTER_LATIN_EXT = (
    "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,"
    "U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF"
)
for _weight in (400, 600):
    _FONTS.append(("Report Sans", "normal", _weight, f"inter-latin-ext-{_weight}-normal.woff2", _INTER_LATIN_EXT))
    _FONTS.append(("Report Sans", "normal", _weight, f"inter-latin-{_weight}-normal.woff2", _INTER_LATIN))


def _font_faces() -> str:
    fonts = _PACKAGE / "fonts"
    notice = (
        "/* Report Serif is Bitstream Charter, from Matthew Butterick's package (practicaltypography.com/charter.html),\n"
        "   with its vertical metrics made to agree across platforms (scripts/fix_charter_metrics.py). Its licence:\n"
        f"   {(fonts / 'charter-license.txt').read_text(encoding='utf-8').strip()}\n\n"
        "   Report Sans is Inter (https://github.com/rsms/inter), Latin subsets from Fontsource 5.3.2.\n"
        "   Copyright 2016 The Inter Project Authors. Licensed under the SIL Open Font License 1.1,\n"
        "   https://openfontlicense.org */\n"
    )
    faces = []
    for family, style, weight, name, unicode_range in _FONTS:
        data = base64.b64encode((fonts / name).read_bytes()).decode("ascii")
        rng = f"unicode-range:{unicode_range};" if unicode_range else ""
        faces.append(
            f'@font-face{{font-family:"{family}";font-style:{style};font-weight:{weight};{rng}'
            f'src:url(data:font/woff2;base64,{data}) format("woff2")}}'
        )
    return notice + "\n".join(faces) + "\n"


def stylesheet() -> str:
    """The stylesheet, readable rules first, then the embedded fonts."""
    return (_PACKAGE / "obs-report.css").read_text(encoding="utf-8") + "\n" + _font_faces()


def script() -> str:
    return (_PACKAGE / "obs-report.js").read_text(encoding="utf-8")


def write_assets(folder) -> list[Path]:
    """Write the stylesheet and the script into folder (made if missing); return their paths."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    css, js = folder / CSS_NAME, folder / JS_NAME
    css.write_text(stylesheet(), encoding="utf-8")
    js.write_text(script(), encoding="utf-8")
    return [css, js]


def head(prefix: str = "assets/") -> str:
    """The tags that load the assets, for a page whose path to the assets folder is prefix."""
    return (
        f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<link rel="stylesheet" href="{prefix}{CSS_NAME}">\n'
        f'<script src="{prefix}{JS_NAME}" defer></script>'
    )
