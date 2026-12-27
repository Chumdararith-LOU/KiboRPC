#!/usr/bin/env python3
"""Losslessly rescale phone-first 480-wide SVGs to 340-wide SVGs.

Targets:
  - docs/source/_static/images/module-6.1/*.svg (32 SVGs, used by Module 3.1)
  - docs/source/_static/images/module-5.5/*.svg (28 SVGs, used by Module 6.1)
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "source/_static/images"
FOLDERS = [ROOT / "module-6.1", ROOT / "module-5.5"]
SCALE = 340.0 / 480.0

ET.register_namespace("", "http://www.w3.org/2000/svg")

NUM_ATTRS = {
    "x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry",
    "width", "height", "font-size",
}
NUM_TOKEN_RE = re.compile(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")
TRANS_RE = re.compile(r"^translate\(\s*([^,\s)]+)(?:[\s,]+([^)]+))?\s*\)$")


def fmt(v: float, nd: int = 1) -> str:
    s = f"{v:.{nd}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def scale_nums(text: str, nd: int = 1) -> str:
    return NUM_TOKEN_RE.sub(lambda m: fmt(float(m.group(0)) * SCALE, nd), text)


def walk(elem: ET.Element, in_defs: bool) -> None:
    local = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
    now_in_defs = in_defs or local in ("defs", "marker")
    if local == "svg":
        vb = elem.attrib.get("viewBox", "")
        parts = re.split(r"[\s,]+", vb.strip())
        assert len(parts) == 4, f"Unexpected viewBox: {vb!r}"
        x0, y0, w, h = map(float, parts)
        if abs(w - 340.0) < 0.2:
            return  # already rescaled
        assert abs(w - 480.0) < 0.5, f"Expected ~480 viewBox width, got {w}"
        nw = 340.0
        nh = h * SCALE
        elem.attrib["width"] = "340"
        elem.attrib["height"] = fmt(nh, 1)
        elem.attrib["viewBox"] = f"{fmt(x0 * SCALE, 1)} {fmt(y0 * SCALE, 1)} 340 {fmt(nh, 1)}"
    elif not now_in_defs:
        for attr in list(elem.attrib.keys()):
            if attr in NUM_ATTRS:
                raw = elem.attrib[attr]
                m = NUM_TOKEN_RE.fullmatch(raw.strip())
                if m:
                    elem.attrib[attr] = fmt(float(raw) * SCALE, 1)
            elif attr == "stroke-width":
                raw = elem.attrib[attr]
                if NUM_TOKEN_RE.fullmatch(raw.strip()):
                    elem.attrib[attr] = fmt(float(raw) * SCALE, 2)
            elif attr == "stroke-dasharray":
                elem.attrib[attr] = scale_nums(elem.attrib[attr], 1)
            elif attr == "transform":
                tr = elem.attrib[attr].strip()
                tm = TRANS_RE.match(tr)
                assert tm, f"Unsupported transform: {tr!r}"
                tx = float(tm.group(1)) * SCALE
                if tm.group(2) is not None:
                    ty = float(tm.group(2)) * SCALE
                    elem.attrib[attr] = f"translate({fmt(tx, 1)} {fmt(ty, 1)})"
                else:
                    elem.attrib[attr] = f"translate({fmt(tx, 1)})"
            elif attr == "d" and local == "path":
                d_val = elem.attrib[attr]
                assert not re.search(r"[Aa]", d_val), f"Arc command found in path: {d_val[:80]!r}"
                elem.attrib[attr] = scale_nums(d_val, 1)

    for child in list(elem):
        walk(child, now_in_defs)


def validate(path: Path) -> None:
    root = ET.parse(path).getroot()
    titles = [c for c in list(root) if c.tag.endswith("title") and (c.text or "").strip()]
    assert titles, f"{path.name}: missing root <title>"
    vb_w = float(root.attrib["viewBox"].split()[2])
    assert vb_w <= 340.0, f"{path.name}: viewBox width {vb_w} > 340"
    sizes = [
        float(NUM_TOKEN_RE.match(el.attrib["font-size"]).group(0))
        for el in root.iter()
        if el.tag.endswith(("text", "tspan")) and "font-size" in el.attrib
    ]
    if sizes:
        assert min(sizes) >= 10.0, f"{path.name}: min font {min(sizes):.2f} < 10.0"


def main() -> None:
    total = 0
    for folder in FOLDERS:
        svgs = sorted(folder.glob("*.svg"))
        for p in svgs:
            tree = ET.parse(p)
            walk(tree.getroot(), False)
            tree.write(p, encoding="utf-8", xml_declaration=False)
            validate(p)
            total += 1
        print(f"Rescaled & validated {len(svgs)} SVGs in {folder.name}/")
    print(f"DONE: {total} SVGs rescaled to width=340.")


if __name__ == "__main__":
    main()
