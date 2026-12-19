import re
import tomllib
from pathlib import Path

import obs_report_style as style

ROOT = Path(__file__).parent.parent


def test_version_names_the_files():
    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    assert style.VERSION == version
    assert style.CSS_NAME == f"obs-report-{version}.css"
    assert style.JS_NAME == f"obs-report-{version}.js"


def test_write_assets(tmp_path):
    paths = style.write_assets(tmp_path / "reports" / "assets")
    assert [p.name for p in paths] == [style.CSS_NAME, style.JS_NAME]
    assert all(p.is_file() for p in paths)


def test_stylesheet_embeds_every_font_with_its_licence():
    css = style.stylesheet()
    faces = re.findall(r"@font-face\{[^}]*\}", css)
    assert len(faces) == 8
    assert all("url(data:font/woff2;base64," in f for f in faces)
    assert "url(" not in css.replace("url(data:", "")  # nothing to fetch: the page opens offline
    assert "BITSTREAM CHARTER is a registered trademark of Bitstream Inc." in css
    assert "SIL Open Font License" in css


def test_fonts_are_woff2():
    for path in (ROOT / "src" / "obs_report_style" / "fonts").glob("*.woff2"):
        assert path.read_bytes()[:4] == b"wOF2", path.name


def test_script_has_the_sorter_and_its_licence():
    js = style.script()
    assert "tofsjonas/sortable" in js and "Unlicense" in js
    assert "DOMContentLoaded" in js


def test_head():
    tags = style.head("../assets/")
    assert f'href="../assets/{style.CSS_NAME}"' in tags
    assert f'src="../assets/{style.JS_NAME}" defer' in tags
    assert 'name="viewport"' in tags
