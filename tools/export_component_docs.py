"""Export every component bundle to docs/components.json (feeds the docs site).

Re-run after any metadata.json change; tests/test_export_component_docs.py
fails when docs/components.json is out of date. `--check` only compares.
"""
import argparse
import base64
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMPORT_RE = re.compile(r"^\s*from crc_modules\.([\w.]+) import", re.M)


def _desc(p):
    return {"en": p.get("description", ""), "pt": p.get("description_pt")}


def _input(p):
    return {
        "name": p["name"],
        "nickname": p.get("nickname", p["name"]),
        "typeHint": p.get("typeHintID", "ghdoc"),
        "access": p.get("scriptParamAccess", "item"),
        "optional": p.get("optional", True),
        "description": _desc(p),
    }


def _component(d):
    meta = json.loads((d / "metadata.json").read_text(encoding="utf-8-sig"))
    icon = d / "icon.png"
    if not icon.is_file():
        raise FileNotFoundError(f"{d.name}: missing icon.png")
    svg = d / "icon.svg"
    if not svg.is_file():
        raise FileNotFoundError(f"{d.name}: missing icon.svg")
    gh = meta.get("ghpython", {})
    code = (d / "code.py").read_text(encoding="utf-8")
    return {
        "id": d.name,
        "name": meta["name"],
        "nickname": meta.get("nickname", meta["name"]),
        "subcategory": meta["subcategory"],
        "exposure": meta.get("exposure"),
        "componentVersion": meta.get("componentVersion"),
        "date": meta.get("date"),
        "sdk": bool(gh.get("isAdvancedMode", False)),
        "description": _desc(meta),
        "icon": "data:image/png;base64," + base64.b64encode(icon.read_bytes()).decode("ascii"),
        "iconSvg": svg.read_text(encoding="utf-8").strip(),
        "modules": sorted(set(IMPORT_RE.findall(code))),
        "inputs": [_input(p) for p in gh.get("inputParameters", [])],
        "outputs": [{"name": p["name"], "description": _desc(p)}
                    for p in gh.get("outputParameters", [])],
    }


def build_docs(components_dir, pyproject):
    version = tomllib.loads(Path(pyproject).read_text(encoding="utf-8"))["project"]["version"]
    dirs = sorted(d for d in Path(components_dir).iterdir() if d.is_dir())
    return {"pluginVersion": version, "components": [_component(d) for d in dirs]}


def dumps(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--components", type=Path, default=ROOT / "build" / "components")
    ap.add_argument("--pyproject", type=Path, default=ROOT / "pyproject.toml")
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "components.json")
    ap.add_argument("--check", action="store_true", help="exit 1 if --out differs")
    args = ap.parse_args(argv)
    data = build_docs(args.components, args.pyproject)
    text = dumps(data)
    if args.check:
        current = args.out.read_text(encoding="utf-8") if args.out.is_file() else None
        if current != text:
            print(f"{args.out} is out of date; re-run tools/export_component_docs.py")
            return 1
        return 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    try:
        shown = args.out.relative_to(ROOT)
    except ValueError:
        shown = args.out
    print(f"{len(data['components'])} components -> {shown.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
