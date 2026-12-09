"""Brand logo files: both exist; the mono one carries no fixed colour."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
COLOUR = re.compile(r'(?:fill|stroke)\s*[:=]\s*"?\s*(#[0-9a-fA-F]{3,8}|rgb\()')


def test_logos_exist():
    for n in ("logo_carcara.svg", "logo_carcara_mono.svg"):
        assert (ASSETS / n).read_text(encoding="utf-8").lstrip().startswith(("<svg", "<?xml"))


def test_mono_logo_has_no_fixed_colour():
    t = (ASSETS / "logo_carcara_mono.svg").read_text(encoding="utf-8")
    assert "viewBox" in t and not COLOUR.search(t)
    assert "currentColor" in t
