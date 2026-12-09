import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import export_component_docs as ecd  # noqa: E402

PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000d49444154789c6360000002000001e221bc330000000049454e44ae426082"
)


def make_bundle(root, name, meta=None, code="", icon=True, encoding="utf-8", svg=True):
    d = root / name
    d.mkdir(parents=True)
    base = {
        "name": name[4:],
        "nickname": "N",
        "subcategory": "03.Utilities",
        "description": "desc",
        "exposure": 2,
        "componentVersion": "0.5-01",
        "date": "2026-01-01",
        "ghpython": {"isAdvancedMode": False, "inputParameters": [], "outputParameters": []},
    }
    base.update(meta or {})
    (d / "metadata.json").write_text(json.dumps(base, ensure_ascii=False), encoding=encoding)
    (d / "code.py").write_text(code, encoding="utf-8")
    if icon:
        (d / "icon.png").write_bytes(PNG)
    if svg:
        (d / "icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"/>', encoding="utf-8")
    return d


@pytest.fixture
def pyproject(tmp_path):
    p = tmp_path / "pyproject.toml"
    p.write_text('[project]\nversion = "9.9.9"\n', encoding="utf-8")
    return p


def build(tmp_path, pyproject):
    return ecd.build_docs(tmp_path / "components", pyproject)


def test_shape_and_values(tmp_path, pyproject):
    make_bundle(tmp_path / "components", "CRC_A")
    data = build(tmp_path, pyproject)
    c = data["components"][0]
    assert data["pluginVersion"] == "9.9.9"
    assert c["id"] == "CRC_A"
    assert c["description"] == {"en": "desc", "pt": None}
    assert c["icon"].startswith("data:image/png;base64,")
    assert c["sdk"] is False


def test_description_pt_exported(tmp_path, pyproject):
    gh = {
        "isAdvancedMode": False,
        "inputParameters": [{"name": "x", "description": "d", "description_pt": "dp"}],
        "outputParameters": [{"name": "y", "description": "d", "description_pt": "op"}],
    }
    make_bundle(tmp_path / "components", "CRC_A", {"description_pt": "cp", "ghpython": gh})
    c = build(tmp_path, pyproject)["components"][0]
    assert c["description"]["pt"] == "cp"
    assert c["inputs"][0]["description"]["pt"] == "dp"
    assert c["outputs"][0]["description"]["pt"] == "op"


def test_param_defaults_filled(tmp_path, pyproject):
    gh = {
        "isAdvancedMode": False,
        "inputParameters": [{"name": "x", "description": "d"}],
        "outputParameters": [{"name": "y", "description": "o", "typeHintID": "str"}],
    }
    make_bundle(tmp_path / "components", "CRC_A", {"ghpython": gh})
    c = build(tmp_path, pyproject)["components"][0]
    assert c["inputs"] == [{
        "name": "x", "nickname": "x", "typeHint": "ghdoc", "access": "item",
        "optional": True, "description": {"en": "d", "pt": None},
    }]
    assert c["outputs"] == [{"name": "y", "description": {"en": "o", "pt": None}}]


def test_modules_from_imports(tmp_path, pyproject):
    code = (
        "from crc_modules.db.query import run_query\n"
        "from crc_modules.db.query import run_command\n"
        "if 1:\n"
        "    from crc_modules.rhino.preview import PreviewPayload\n"
    )
    make_bundle(tmp_path / "components", "CRC_A", code=code)
    assert build(tmp_path, pyproject)["components"][0]["modules"] == ["db.query", "rhino.preview"]


def test_bom_metadata_is_read(tmp_path, pyproject):
    make_bundle(tmp_path / "components", "CRC_A", encoding="utf-8-sig")
    assert build(tmp_path, pyproject)["components"][0]["id"] == "CRC_A"


def test_sorted_by_id(tmp_path, pyproject):
    make_bundle(tmp_path / "components", "CRC_B")
    make_bundle(tmp_path / "components", "CRC_A")
    assert [c["id"] for c in build(tmp_path, pyproject)["components"]] == ["CRC_A", "CRC_B"]


def test_missing_icon_raises(tmp_path, pyproject):
    make_bundle(tmp_path / "components", "CRC_A", icon=False)
    with pytest.raises(FileNotFoundError, match="CRC_A"):
        build(tmp_path, pyproject)


def test_main_writes_utf8_lf(tmp_path, pyproject):
    make_bundle(tmp_path / "components", "CRC_A", {"description_pt": "ação"})
    out = tmp_path / "out.json"
    rc = ecd.main(["--components", str(tmp_path / "components"),
                   "--pyproject", str(pyproject), "--out", str(out)])
    raw = out.read_bytes()
    assert rc == 0
    assert "ã".encode() in raw
    assert b"\r\n" not in raw
    assert b"\\u00e3" not in raw


def test_real_bundles():
    data = ecd.build_docs(ROOT / "build" / "components", ROOT / "pyproject.toml")
    comps = data["components"]
    assert len(comps) == 32
    assert {c["subcategory"] for c in comps} <= {
        "01.Modeling", "02.Queries", "03.Utilities", "04.Dataviz"}
    assert sum(c["sdk"] for c in comps) == 10
    assert all(c["modules"] for c in comps)


def test_components_json_in_sync():
    data = ecd.build_docs(ROOT / "build" / "components", ROOT / "pyproject.toml")
    on_disk = (ROOT / "docs" / "components.json").read_text(encoding="utf-8")
    assert ecd.dumps(data) == on_disk


def test_all_pt_present():
    data = ecd.build_docs(ROOT / "build" / "components", ROOT / "pyproject.toml")
    for c in data["components"]:
        for d in [c["description"]] + [p["description"] for p in c["inputs"] + c["outputs"]]:
            assert isinstance(d["pt"], str) and d["pt"].strip(), c["id"]


def test_icon_svg_exported(tmp_path, pyproject):
    make_bundle(tmp_path / "components", "CRC_A")
    c = build(tmp_path, pyproject)["components"][0]
    assert c["iconSvg"].startswith("<svg")


def test_missing_icon_svg_raises(tmp_path, pyproject):
    make_bundle(tmp_path / "components", "CRC_A", svg=False)
    with pytest.raises(FileNotFoundError, match="CRC_A: missing icon.svg"):
        build(tmp_path, pyproject)


def test_real_bundles_have_svg_icons():
    data = ecd.build_docs(ROOT / "build" / "components", ROOT / "pyproject.toml")
    assert all(c["iconSvg"].lstrip().startswith("<svg") for c in data["components"])
