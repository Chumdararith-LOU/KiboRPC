#!/usr/bin/env python3
"""Automated rulebook linter for the Kibo-RPC 7th Engineering Handbook.

Enforces the measurable standards in docs/HANDBOOK_RULEBOOK.md across one or
more module Markdown files (or all 36 modules with --all).

Usage:
    python3 docs/tools/check_handbook_rules.py docs/source/part-01-foundations/module-1.2.md
    python3 docs/tools/check_handbook_rules.py --all
    python3 docs/tools/check_handbook_rules.py --all --json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
DOCS_DIR = SCRIPT_DIR.parent
SOURCE_DIR = DOCS_DIR / "source"

H1_RE = re.compile(r"^# Module \d+\.\d+ — .+")
SINGLE_READER_RE = re.compile(r"\byour (?:module|project|repo(?:sitory)?)\b", re.IGNORECASE)
FENCED_CODE_RE = re.compile(r"```(?:[a-zA-Z0-9_-]*)(?!\s*\{(?:figure|image|raw)\}).*?\n.*?```", re.DOTALL)
RAW_HTML_BLOCK_RE = re.compile(r"```\{raw\}\s*html\s*\n(.*?)```", re.DOTALL)
RAW_HTML_MATH_RE = re.compile(r"\$[^$\n]{1,120}\$")
MYST_FIG_RE = re.compile(r"```\{(figure|image)\}\s+([^\s\n]+)\n(.*?)```", re.DOTALL)
MD_IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_IMG_RE = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
HTML_IFRAME_RE = re.compile(r"<iframe\b[^>]*>", re.IGNORECASE)
ATTR_RE = re.compile(r'([a-zA-Z_:][-a-zA-Z0-9_.:]*)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')')
EXT_URL_RE = re.compile(
    r"""(?:\b(?:src|href)\s*=\s*["'](https?://[^"']+)["']|\bfetch\s*\(\s*["'](https?://[^"']+)["'])""",
    re.IGNORECASE,
)
XML_NS_PREFIXES = (
    "http://www.w3.org/2000/svg",
    "http://www.w3.org/1998/Math/MathML",
    "http://www.w3.org/1999/xhtml",
    "http://www.w3.org/1999/xlink",
)
PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
SCRIPT_TAG_RE = re.compile(r"<script\b[^>]*>([\s\S]*?)</script>", re.IGNORECASE)
FONT_SIZE_STYLE_RE = re.compile(r"font-size\s*:\s*([0-9]+(?:\.[0-9]+)?)\s*(?:px|pt)?", re.IGNORECASE)
NUM_RE = re.compile(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*(?:px|pt|em|rem)?\s*$", re.IGNORECASE)


def parse_attrs(tag: str) -> Dict[str, str]:
    attrs: Dict[str, str] = {}
    for m in ATTR_RE.finditer(tag):
        key = m.group(1).lower()
        val = m.group(2) if m.group(2) is not None else m.group(3)
        attrs[key] = val
    return attrs


def strip_non_prose_code(text: str) -> str:
    """Remove fenced code blocks (except raw HTML/figure/image) and inline code."""
    cleaned = RAW_HTML_BLOCK_RE.sub("", text)
    cleaned = re.sub(r"```(?:python|py|bash|sh|json|yaml|yml|cpp|c|text|console|js|javascript|html|css|xml|md|markdown)?\n.*?```", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    return cleaned


def is_external_or_data_url(url: str) -> bool:
    u = url.strip().lower()
    return u.startswith(("http://", "https://", "data:", "mailto:", "#", "//"))


def extract_media_refs(md_path: Path, text: str) -> Tuple[List[Tuple[str, str]], List[str]]:
    """Return (image_refs: [(src, alt)], iframe_srcs: [src])."""
    image_refs: List[Tuple[str, str]] = []
    iframe_srcs: List[str] = []

    # 1. Raw HTML blocks and inline HTML tags
    for m in HTML_IMG_RE.finditer(text):
        attrs = parse_attrs(m.group(0))
        src = attrs.get("src", "").strip()
        alt = attrs.get("alt", "").strip()
        if src:
            image_refs.append((src, alt))

    for m in HTML_IFRAME_RE.finditer(text):
        attrs = parse_attrs(m.group(0))
        src = attrs.get("src", "").strip()
        if src:
            iframe_srcs.append(src)

    # 2. MyST {figure} and {image} directives
    for m in MYST_FIG_RE.finditer(text):
        src = m.group(2).strip()
        body = m.group(3)
        alt_m = re.search(r"^:alt:\s*(.+)$", body, re.MULTILINE)
        alt = alt_m.group(1).strip() if alt_m else ""
        if src:
            image_refs.append((src, alt))

    # 3. Standard Markdown ![alt](src)
    # Strip raw HTML & code blocks so we don't match fake examples inside code
    prose_only = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    for m in MD_IMG_RE.finditer(prose_only):
        alt = m.group(1).strip()
        src = m.group(2).strip()
        if src:
            image_refs.append((src, alt))

    return image_refs, iframe_srcs


def alt_is_descriptive(alt: str, src: str) -> Tuple[bool, str]:
    alt_clean = " ".join(alt.split())
    if not alt_clean:
        return False, "missing alt text"
    words = [w for w in re.split(r"\s+", alt_clean) if w]
    stem_words = re.sub(r"[-_]+", " ", Path(src).stem).strip().lower()
    if alt_clean.lower() == stem_words:
        return False, f"alt matches filename slug ({alt_clean!r})"
    if len(words) < 4:
        return False, f"alt too short ({len(words)} words: {alt_clean!r})"
    return True, ""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def discover_all_modules() -> List[Path]:
    return sorted(SOURCE_DIR.glob("part-0*/module-*.md"))


def build_photo_hash_index(modules: Sequence[Path]) -> Dict[str, Set[str]]:
    """Map photo SHA-256 -> set of module relative paths that reference it."""
    index: Dict[str, Set[str]] = defaultdict(set)
    for mod in modules:
        text = mod.read_text(encoding="utf-8")
        image_refs, _ = extract_media_refs(mod, text)
        rel_mod = str(mod.relative_to(SOURCE_DIR))
        for src, _ in image_refs:
            if is_external_or_data_url(src):
                continue
            target = (mod.parent / src.split("#")[0].split("?")[0]).resolve()
            if target.is_file() and target.suffix.lower() in PHOTO_EXTS:
                index[sha256_file(target)].add(rel_mod)
    return index


def inspect_svg(svg_path: Path) -> Dict[str, object]:
    result: Dict[str, object] = {
        "valid_xml": False,
        "has_root_title": False,
        "viewbox_width": None,
        "min_font_raw": None,
        "min_font_mobile": None,
        "error": None,
    }
    try:
        tree = ET.parse(svg_path)
    except ET.ParseError as exc:
        result["error"] = f"invalid XML: {exc}"
        return result

    result["valid_xml"] = True
    root = tree.getroot()

    # Check direct child <title> (namespace-aware)
    for child in list(root):
        local = child.tag.split("}")[-1] if "}" in child.tag else child.tag
        if local == "title" and (child.text or "").strip():
            result["has_root_title"] = True
            break

    vb = root.attrib.get("viewBox") or root.attrib.get("viewbox")
    vb_width: Optional[float] = None
    if vb:
        parts = re.split(r"[\s,]+", vb.strip())
        if len(parts) == 4:
            try:
                vb_width = float(parts[2])
            except ValueError:
                vb_width = None
    result["viewbox_width"] = vb_width

    # Collect font-size across <text> and <tspan> nodes
    sizes: List[float] = []
    for elem in root.iter():
        local = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
        if local not in ("text", "tspan"):
            continue
        fs_attr = elem.attrib.get("font-size")
        if fs_attr:
            nm = NUM_RE.match(fs_attr)
            if nm:
                sizes.append(float(nm.group(1)))
        style_attr = elem.attrib.get("style", "")
        if style_attr:
            sm = FONT_SIZE_STYLE_RE.search(style_attr)
            if sm:
                sizes.append(float(sm.group(1)))

    if sizes:
        min_raw = min(sizes)
        result["min_font_raw"] = min_raw
        if vb_width and vb_width > 0:
            result["min_font_mobile"] = min_raw * (340.0 / vb_width)

    return result


def count_metrics(text: str) -> Dict[str, int]:
    h2_count = len(re.findall(r"^##\s+", text, re.MULTILINE))
    # Display equations: $$...$$ and \[...\]
    no_code = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    dollar_eq = len(re.findall(r"\$\$.+?\$\$", no_code, re.DOTALL))
    bracket_eq = len(re.findall(r"\\\[.+?\\\]", no_code, re.DOTALL))
    # Markdown tables: count separator lines like |---|---|
    table_count = len(re.findall(r"^\|?\s*:?-{2,}:?\s*\|.*$", no_code, re.MULTILINE))
    # Also count HTML tables in raw HTML blocks
    html_table_count = len(re.findall(r"<table\b", text, re.IGNORECASE))
    return {
        "h2_count": h2_count,
        "display_eq": dollar_eq + bracket_eq,
        "tables": table_count + html_table_count,
    }


def check_widget(widget_path: Path, node_bin: Optional[str]) -> List[str]:
    issues: List[str] = []
    if not widget_path.is_file():
        return [f"missing widget file: {widget_path.name}"]

    html = widget_path.read_text(encoding="utf-8", errors="replace")

    # Check external URLs (ignoring XML namespaces)
    for m in EXT_URL_RE.finditer(html):
        url = (m.group(1) or m.group(2) or "").strip()
        if any(url.startswith(ns) for ns in XML_NS_PREFIXES):
            continue
        issues.append(f"widget {widget_path.name} loads external URL: {url}")

    # Syntax-check inline <script> blocks with node --check
    if node_bin:
        for idx, sm in enumerate(SCRIPT_TAG_RE.finditer(html), start=1):
            js = sm.group(1)
            if not js.strip():
                continue
            with tempfile.NamedTemporaryFile(suffix=".js", mode="w", encoding="utf-8") as tmp:
                tmp.write(js)
                tmp.flush()
                proc = subprocess.run(
                    [node_bin, "--check", tmp.name],
                    capture_output=True,
                    text=True,
                )
                if proc.returncode != 0:
                    err_line = (proc.stderr or proc.stdout).strip().splitlines()[0]
                    issues.append(f"widget {widget_path.name} JS syntax error (script #{idx}): {err_line}")

    return issues


def check_module(
    mod_path: Path,
    photo_hash_index: Dict[str, Set[str]],
    node_bin: Optional[str],
) -> Dict[str, object]:
    text = mod_path.read_text(encoding="utf-8")
    rel_mod = (
        str(mod_path.resolve().relative_to(SOURCE_DIR.resolve()))
        if mod_path.resolve().is_relative_to(SOURCE_DIR.resolve())
        else str(mod_path)
    )
    failures: List[Tuple[str, str]] = []  # (category, message)

    # 1. H1 format
    h1_m = re.search(r"^# .+$", text, re.MULTILINE)
    if not h1_m:
        failures.append(("h1_format", "missing H1 heading"))
    elif not H1_RE.match(h1_m.group(0)):
        failures.append(("h1_format", f"H1 does not match '# Module X.Y — ...': {h1_m.group(0)!r}"))

    # 2. No single-reader phrasing
    prose = strip_non_prose_code(text)
    sr_hits = SINGLE_READER_RE.findall(prose)
    if sr_hits:
        failures.append(("single_reader", f"{len(sr_hits)} single-reader phrase(s): {sorted(set(sr_hits))}"))

    # 2b. No literal TeX math ($...$) inside {raw} html blocks
    raw_math_hits: List[str] = []
    for rm in RAW_HTML_BLOCK_RE.finditer(text):
        # Strip inline <script>/<style> blocks just in case
        body = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", "", rm.group(1), flags=re.DOTALL | re.IGNORECASE)
        raw_math_hits.extend(RAW_HTML_MATH_RE.findall(body))
    if raw_math_hits:
        failures.append(("raw_html_math", f"literal TeX math inside raw html block: {raw_math_hits[:3]}"))

    # 3. Media and widget checks
    image_refs, iframe_srcs = extract_media_refs(mod_path, text)
    svg_seen: Set[Path] = set()
    photo_seen: Set[Path] = set()
    max_vb_w: Optional[float] = None
    min_mobile_font: Optional[float] = None
    checked_svg_xml: Dict[Path, Dict[str, object]] = {}

    for src, alt in image_refs:
        if is_external_or_data_url(src):
            failures.append(("external_media", f"external image URL in lesson: {src}"))
            continue
        clean_src = src.split("#")[0].split("?")[0]
        target = (mod_path.parent / clean_src).resolve()
        if not target.is_file():
            failures.append(("broken_link", f"missing image file: {src}"))
            continue

        ext = target.suffix.lower()
        ok_alt, alt_err = alt_is_descriptive(alt, src)
        if not ok_alt:
            failures.append(("bad_alt", f"{Path(clean_src).name}: {alt_err}"))

        if ext == ".svg":
            svg_seen.add(target)
            if target not in checked_svg_xml:
                info = inspect_svg(target)
                checked_svg_xml[target] = info
                if not info["valid_xml"]:
                    failures.append(("svg_xml", f"{target.name}: {info['error']}"))
                    continue
                if not info["has_root_title"]:
                    failures.append(("svg_title", f"{target.name}: missing root <title>"))
                vb_w = info["viewbox_width"]
                if vb_w is None:
                    failures.append(("svg_viewbox", f"{target.name}: missing or invalid viewBox"))
                else:
                    max_vb_w = vb_w if max_vb_w is None else max(max_vb_w, vb_w)
                    if vb_w > 340.0:
                        failures.append(("svg_width", f"{target.name}: viewBox width {vb_w:.0f} > 340"))
                mf = info["min_font_mobile"]
                if mf is not None:
                    min_mobile_font = mf if min_mobile_font is None else min(min_mobile_font, mf)
                    if mf < 9.0:
                        failures.append(
                            (
                                "svg_mobile_font",
                                f"{target.name}: mobile font {mf:.1f}px < 9.0px (raw {info['min_font_raw']} at vb={vb_w})",
                            )
                        )
        elif ext in PHOTO_EXTS:
            photo_seen.add(target)
            # Credits check
            if target.parent.name == "photos":
                if not (target.parent / "credits.html").is_file():
                    failures.append(("photo_credits", f"{target.name}: missing photos/credits.html"))
            else:
                if not (target.parent / "credits.html").is_file() and not (target.parent / "photos" / "credits.html").is_file():
                    failures.append(("photo_credits", f"{target.name}: missing credits.html in {target.parent.name}/"))
            # Reuse check across all modules
            digest = sha256_file(target)
            users = photo_hash_index.get(digest, set())
            if len(users) > 1:
                others = sorted(u for u in users if u != rel_mod)
                failures.append(
                    ("photo_reuse", f"{target.name}: reused in {len(others)} other module(s) (e.g. {others[0]})")
                )

    widget_seen: Set[Path] = set()
    for src in iframe_srcs:
        if is_external_or_data_url(src):
            failures.append(("external_widget", f"external iframe URL: {src}"))
            continue
        clean_src = src.split("#")[0].split("?")[0]
        target = (mod_path.parent / clean_src).resolve()
        if not target.is_file():
            failures.append(("broken_link", f"missing widget file: {src}"))
            continue
        widget_seen.add(target)
        for issue in check_widget(target, node_bin):
            failures.append(("widget", issue))

    metrics = count_metrics(text)
    mod_id_m = re.search(r"module-(\d+\.\d+)\.md$", mod_path.name)
    mod_id = mod_id_m.group(1) if mod_id_m else mod_path.stem

    return {
        "module": mod_id,
        "path": rel_mod,
        "status": "PASS" if not failures else "FAIL",
        "h2": metrics["h2_count"],
        "eq": metrics["display_eq"],
        "tables": metrics["tables"],
        "svgs": len(svg_seen),
        "max_vb": round(max_vb_w, 1) if max_vb_w is not None else None,
        "min_mob_px": round(min_mobile_font, 1) if min_mobile_font is not None else None,
        "photos": len(photo_seen),
        "widgets": len(widget_seen),
        "failure_count": len(failures),
        "failures": [{"category": c, "message": msg} for c, msg in failures],
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Check Kibo-RPC handbook modules against docs/HANDBOOK_RULEBOOK.md")
    parser.add_argument("modules", nargs="*", help="Module Markdown file path(s) to check")
    parser.add_argument("--all", action="store_true", help="Check all 36 modules in docs/source/part-0*/module-*.md")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = parser.parse_args(argv)

    all_modules = discover_all_modules()
    if args.all:
        targets = all_modules
    elif args.modules:
        targets = [Path(p).resolve() for p in args.modules]
    else:
        parser.error("Provide one or more module paths or --all")

    for t in targets:
        if not t.is_file():
            print(f"ERROR: file not found: {t}", file=sys.stderr)
            return 2

    node_bin = shutil.which("node")
    photo_hash_index = build_photo_hash_index(all_modules)
    results = [check_module(t, photo_hash_index, node_bin) for t in targets]

    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = len(results) - passed

    if args.json:
        cat_counts: Counter[str] = Counter()
        for r in results:
            for f in r["failures"]:  # type: ignore[union-attr]
                cat_counts[f["category"]] += 1
        print(
            json.dumps(
                {
                    "summary": {
                        "total": len(results),
                        "passed": passed,
                        "failed": failed,
                        "node_checked": bool(node_bin),
                        "failures_by_category": dict(cat_counts.most_common()),
                    },
                    "modules": results,
                },
                indent=2,
            )
        )
        return 0 if failed == 0 else 1

    # Human-readable table
    header = (
        f"{'Mod':<5} {'Stat':<4} {'H2':>3} {'Eq':>3} {'Tbl':>3} "
        f"{'SVG':>3} {'MaxVB':>5} {'MinPx':>5} {'Pho':>3} {'Wdg':>3} {'Err':>4}  Path"
    )
    print(header)
    print("-" * len(header))
    for r in results:
        vb_s = f"{r['max_vb']:.0f}" if r["max_vb"] is not None else "-"
        px_s = f"{r['min_mob_px']:.1f}" if r["min_mob_px"] is not None else "-"
        print(
            f"{r['module']:<5} {r['status']:<4} {r['h2']:>3} {r['eq']:>3} {r['tables']:>3} "
            f"{r['svgs']:>3} {vb_s:>5} {px_s:>5} {r['photos']:>3} {r['widgets']:>3} "
            f"{r['failure_count']:>4}  {r['path']}"
        )

    cat_counts = Counter()
    for r in results:
        for f in r["failures"]:  # type: ignore[union-attr]
            cat_counts[f["category"]] += 1

    print()
    print(f"Summary: {passed}/{len(results)} PASS, {failed} FAIL (node syntax check: {'on' if node_bin else 'off'})")
    if cat_counts:
        print("Failures by category:")
        for cat, cnt in cat_counts.most_common():
            print(f"  - {cat}: {cnt}")

        print("\nFailure details:")
        for r in results:
            if not r["failures"]:
                continue
            print(f"  [{r['module']}] {r['path']} ({r['failure_count']} issues):")
            by_cat: Dict[str, List[str]] = defaultdict(list)
            for f in r["failures"]:  # type: ignore[union-attr]
                by_cat[f["category"]].append(f["message"])
            for cat, msgs in by_cat.items():
                sample = msgs[0]
                if len(msgs) == 1:
                    print(f"    - {cat}: {sample}")
                else:
                    print(f"    - {cat} ({len(msgs)}): {sample} ... (+{len(msgs) - 1} more)")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
