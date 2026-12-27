"""Shared handbook HTML card & 340-wide adaptive SVG builders (stdlib only).

All HTML helpers produce dark-mode-native .hb-* / .m12-* markup with zero
literal TeX ($...$) inside raw HTML blocks. All SVG helpers emit 340-wide
adaptive SVGs using currentColor + semantic palette, root <title>, and
font-size >= 10.0 px.
"""

from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

BLUE = "#2563eb"
GREEN = "#16a34a"
ORANGE = "#d97706"
RED = "#dc2626"
SLATE = "#64748b"
MUTED = "#9ca3af"

COL_BADGE = {
    BLUE: "blue",
    GREEN: "green",
    ORANGE: "orange",
    RED: "red",
    SLATE: "",
    MUTED: "",
    "blue": "blue",
    "green": "green",
    "orange": "orange",
    "red": "red",
    "": "",
}

COL_CLS = {
    BLUE: "blue",
    GREEN: "green",
    ORANGE: "orange",
    RED: "red",
    SLATE: "",
    MUTED: "",
}

STYLE = "<style>:root{color:#28313b}@media(prefers-color-scheme:dark){:root{color:#e6e8ed}}</style>"


# ---------------------------------------------------------------------------
# HTML card builders (zero literal $...$ math)
# ---------------------------------------------------------------------------

def _lines_html(lines: Sequence[str]) -> str:
    return "<br>".join(escape(str(s)) for s in lines)


def _cap_html(caption: str) -> str:
    return f'<p class="hb-caption">{escape(caption)}</p>' if caption else ""


def _panel(head: str, lines: Sequence[str], col: str = BLUE) -> str:
    bc = COL_BADGE.get(col, "")
    bcls = f"hb-badge {bc}".strip()
    body = f"<p>{_lines_html(lines)}</p>" if lines else ""
    return f'<div class="hb-panel"><span class="{bcls}">{escape(head)}</span>{body}</div>'


def hb_pair(title: str, a: Tuple[str, Sequence[str], str], b: Tuple[str, Sequence[str], str], caption: str = "") -> str:
    t = f'<div class="hb-title">{escape(title)}</div>' if title else ""
    return f'<div class="hb-card">{t}<div class="hb-grid">{_panel(*a)}{_panel(*b)}</div>{_cap_html(caption)}</div>'


def hb_trio(title: str, items: Sequence[Tuple[str, Sequence[str], str]], caption: str = "") -> str:
    t = f'<div class="hb-title">{escape(title)}</div>' if title else ""
    inner = "".join(_panel(*it) for it in items)
    return f'<div class="hb-card">{t}<div class="hb-grid3">{inner}</div>{_cap_html(caption)}</div>'


def hb_quad(title: str, items: Sequence[Tuple[str, Sequence[str], str]], caption: str = "") -> str:
    t = f'<div class="hb-title">{escape(title)}</div>' if title else ""
    inner = "".join(_panel(*it) for it in items)
    return f'<div class="hb-card">{t}<div class="hb-grid">{inner}</div>{_cap_html(caption)}</div>'


def hb_chain(title: str, items: Sequence[Tuple[str, Sequence[str], str]], caption: str = "") -> str:
    t = f'<div class="hb-title">{escape(title)}</div>' if title else ""
    steps = []
    for i, (head, subs, col) in enumerate(items):
        if i:
            steps.append('<span class="m12-right">&rarr;</span>')
        cc = COL_CLS.get(col, "")
        sub_html = "<br>".join(f'<span class="hb-caption">{escape(str(s))}</span>' for s in subs)
        steps.append(f'<div class="m12-step"><b class="{cc}">{escape(head)}</b>' + (f"<br>{sub_html}" if sub_html else "") + "</div>")
    return f'<div class="hb-card">{t}<div class="m12-steps">{"".join(steps)}</div>{_cap_html(caption)}</div>'


def hb_bars(title: str, rows: Sequence[Tuple[str, float, str, str]], maximum: float, caption: str = "") -> str:
    t = f'<div class="hb-title">{escape(title)}</div>' if title else ""
    parts = []
    for label, val, shown, col in rows:
        pct = max(1.0, min(100.0, (val / maximum) * 100.0))
        parts.append(
            f'<div class="m12-barlabel"><span>{escape(label)}</span><b>{escape(shown)}</b></div>'
            f'<div class="m12-track"><div style="background:{col};width:{pct:.2f}%"></div></div>'
        )
    return f'<div class="hb-card">{t}{"".join(parts)}{_cap_html(caption)}</div>'


def hb_bands(title: str, values: Sequence[str], labels: Sequence[str], unit: str, caption: str = "") -> str:
    colors = [GREEN, BLUE, ORANGE, RED]
    seg_w = 100.0 / len(labels)
    segs = "".join(
        f'<div style="flex:1;background:{colors[i % len(colors)]};color:#fff;text-align:center;font-weight:700;padding:10px 4px;font-size:.95rem">{escape(lab)}</div>'
        for i, lab in enumerate(labels)
    )
    ticks = ["0"] + [str(v) for v in values]
    trow = "".join(f'<span>{escape(tv)}</span>' for tv in ticks)
    return (
        f'<div class="hb-card"><div class="hb-title">{escape(title)}</div>'
        f'<div style="display:flex;border-radius:6px;overflow:hidden;border:1px solid var(--hb-border)">{segs}</div>'
        f'<div style="display:flex;justify-content:space-between;font-size:.82rem;color:var(--hb-muted);margin-top:5px">{trow}<span>{escape(unit)}</span></div>'
        f"{_cap_html(caption)}</div>"
    )


def hb_table(title: str, headers: Sequence[str], rows: Sequence[Sequence[str]], caption: str = "") -> str:
    t = f'<div class="hb-title">{escape(title)}</div>' if title else ""
    ths = "".join(f'<th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">{escape(h)}</th>' for h in headers)
    trs = []
    for row in rows:
        tds = []
        for j, cell in enumerate(row):
            s = str(cell)
            style = "padding:6px 9px;border-bottom:1px solid var(--hb-border);"
            if s in ("Lv3", "PASS", "0°", "0.000°", "Ready", "Delivered"):
                style += "color:var(--hb-green);font-weight:700;"
            elif s in ("Lv2", "FAIL", "Timeout", "Lost"):
                style += "color:var(--hb-red);font-weight:700;"
            elif j == 0:
                style += "font-weight:600;"
            tds.append(f'<td style="{style}">{escape(s)}</td>')
        trs.append("<tr>" + "".join(tds) + "</tr>")
    return (
        f'<div class="hb-card">{t}<div class="wy-table-responsive">'
        f'<table style="width:100%;border-collapse:collapse;font-size:.9rem">'
        f"<thead><tr>{ths}</tr></thead><tbody>{''.join(trs)}</tbody></table></div>"
        f"{_cap_html(caption)}</div>"
    )


def hb_notice(title: str, badge_text: str, col: str, caption: str = "") -> str:
    bc = COL_BADGE.get(col, "")
    bcls = f"hb-badge {bc}".strip()
    return f'<div class="hb-card hb-center"><div class="hb-title">{escape(title)}</div><span class="{bcls}" style="font-size:1rem;padding:6px 14px">{escape(badge_text)}</span>{_cap_html(caption)}</div>'


# ---------------------------------------------------------------------------
# 340-wide adaptive SVG builders
# ---------------------------------------------------------------------------

def svg_defs() -> str:
    items = []
    for name, col in [("ab", BLUE), ("ag", GREEN), ("ao", ORANGE), ("ar", RED), ("am", MUTED), ("as", SLATE)]:
        items.append(
            f'<marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto">'
            f'<path d="M0 1 L9 5 L0 9 Z" fill="{col}"/></marker>'
        )
    return "<defs>" + "".join(items) + "</defs>"


def _mk(col: str) -> str:
    return {BLUE: "ab", GREEN: "ag", ORANGE: "ao", RED: "ar", MUTED: "am", SLATE: "as"}.get(col, "am")


def svg_wrap(h: float, title: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 {h:.1f}" role="img">'
        f"<title>{escape(title)}</title>{STYLE}{svg_defs()}{body}</svg>\n"
    )


def svg_txt(x: float, y: float, s: str, size: float = 10.0, fill: str = "currentColor", w: int = 400, a: str = "start") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" font-weight="{w}" fill="{fill}" text-anchor="{a}">{escape(str(s))}</text>'


def svg_line(x1: float, y1: float, x2: float, y2: float, col: str = MUTED, sw: float = 1.4, arrow: bool = False, dash: bool = False) -> str:
    extra = (f' stroke-dasharray="4,3"' if dash else "") + (f' marker-end="url(#{_mk(col)})"' if arrow else "")
    return f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" stroke="{col}" stroke-width="{sw:.2f}" fill="none"{extra}/>'


def svg_box(x: float, y: float, w: float, h: float, title: str, sub: str = "", col: str = BLUE, sw: float = 1.35) -> str:
    cy = y + (h / 2 - 2 if sub else h / 2 + 3.5)
    out = (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" '
        f'fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-width="{sw:.2f}"/>'
        + svg_txt(x + w / 2, cy, title, 10.0, col, 700, "middle")
    )
    if sub:
        out += svg_txt(x + w / 2, y + h / 2 + 11.5, sub, 10.0, "currentColor", 400, "middle")
    return out


def svg_bot(x: float, y: float, rot: float = 0.0, r: float = 14.0) -> str:
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})">'
        f'<circle cx="0" cy="0" r="{r:.1f}" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="1.8"/>'
        f'<rect x="{r - 2:.1f}" y="-4.5" width="7" height="9" rx="1.5" fill="{BLUE}"/>'
        f'<circle cx="0" cy="0" r="2" fill="{BLUE}"/></g>'
    )


def svg_mark(x: float, y: float, size: float = 22.0, rot: float = 0.0) -> str:
    h = size / 2
    s = size * 0.24
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})">'
        f'<rect x="{-h:.1f}" y="{-h:.1f}" width="{size:.1f}" height="{size:.1f}" rx="1.5" fill="#fff" stroke="#1e293b" stroke-width="1.2"/>'
        f'<rect x="{-size*.32:.1f}" y="{-size*.32:.1f}" width="{s:.1f}" height="{s:.1f}" fill="#1e293b"/>'
        f'<rect x="{size*.08:.1f}" y="{-size*.32:.1f}" width="{s:.1f}" height="{s:.1f}" fill="#1e293b"/>'
        f'<rect x="{-size*.32:.1f}" y="{size*.08:.1f}" width="{s:.1f}" height="{s:.1f}" fill="#1e293b"/>'
        f'<circle cx="{size*.19:.1f}" cy="{size*.19:.1f}" r="{size*.1:.1f}" fill="#1e293b"/></g>'
    )


def svg_fview(x: float, y: float, w: float, h: float, dx: float = 0.0, rot: float = 0.0, msize: float = 24.0) -> str:
    cx, cy = x + w / 2, y + h / 2
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="{SLATE}" fill-opacity="0.10" stroke="{MUTED}" stroke-width="1.1"/>'
        f'<line x1="{cx:.1f}" y1="{y+5:.1f}" x2="{cx:.1f}" y2="{y+h-5:.1f}" stroke="{MUTED}" stroke-width="0.8" opacity="0.5"/>'
        f'<line x1="{x+5:.1f}" y1="{cy:.1f}" x2="{x+w-5:.1f}" y2="{cy:.1f}" stroke="{MUTED}" stroke-width="0.8" opacity="0.5"/>'
        + svg_mark(cx + dx, cy, msize, rot)
        + f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2" fill="{ORANGE}"/>'
    )


def svg_arc(x: float, y: float, r: float, a_deg: float, b_deg: float, col: str = ORANGE) -> str:
    aa, bb = math.radians(a_deg), math.radians(b_deg)
    x1, y1 = x + r * math.cos(aa), y - r * math.sin(aa)
    x2, y2 = x + r * math.cos(bb), y - r * math.sin(bb)
    large = int(abs(b_deg - a_deg) > 180)
    sweep = int(b_deg < a_deg)
    return f'<path d="M{x1:.1f} {y1:.1f} A{r:.1f} {r:.1f} 0 {large} {sweep} {x2:.1f} {y2:.1f}" fill="none" stroke="{col}" stroke-width="1.5" stroke-dasharray="3,2"/>'


def svg_plot(
    title: str,
    series: Sequence[Tuple[str, Sequence[Tuple[float, float]], str]],
    xmax: float,
    ymax: float,
    xticks: Sequence[float],
    yticks: Sequence[float],
    xlab: str,
    ylab: str,
    markers: Sequence[Tuple[float, float, str]] = (),
    ymin: float = 0.0,
) -> str:
    x0, x1, y_top, y_bot = 42.0, 326.0, 40.0, 174.0
    X = lambda v: x0 + (v / xmax) * (x1 - x0)
    Y = lambda v: y_bot - ((v - ymin) / (ymax - ymin)) * (y_bot - y_top)
    parts: List[str] = []
    # Top legend
    step_x = 300.0 / max(1, len(series))
    for k, (lab, _, col) in enumerate(series):
        lx = 16.0 + k * step_x
        parts.append(f'<path d="M{lx:.1f} 16 h12" stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>')
        parts.append(svg_txt(lx + 16, 19.5, lab, 10.0, "currentColor", 500))
    # Grid
    for v in yticks:
        yy = Y(v)
        parts.append(f'<line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{MUTED}" opacity="0.28"/>')
        parts.append(svg_txt(x0 - 5, yy + 3.5, f"{v:g}", 10.0, "currentColor", 400, "end"))
    for v in xticks:
        xx = X(v)
        parts.append(f'<line x1="{xx:.1f}" y1="{y_top:.1f}" x2="{xx:.1f}" y2="{y_bot:.1f}" stroke="{MUTED}" opacity="0.16"/>')
        parts.append(svg_txt(xx, y_bot + 14, f"{v:g}", 10.0, "currentColor", 400, "middle"))
    parts.append(f'<path d="M{x0:.1f} {y_top:.1f} V{y_bot:.1f} H{x1:.1f}" stroke="currentColor" stroke-width="1.2" fill="none"/>')
    parts.append(svg_txt((x0 + x1) / 2, 206, xlab, 10.2, "currentColor", 500, "middle"))
    parts.append(f'<text x="12" y="{(y_top + y_bot)/2:.1f}" transform="rotate(-90 12 {(y_top + y_bot)/2:.1f})" text-anchor="middle" font-size="10.2" fill="currentColor">{escape(ylab)}</text>')
    for _, pts, col in series:
        pd = " ".join(f"{X(px):.1f},{Y(py):.1f}" for px, py in pts)
        parts.append(f'<polyline points="{pd}" fill="none" stroke="{col}" stroke-width="2.2"/>')
    for mx, my, mc in markers:
        parts.append(f'<circle cx="{X(mx):.1f}" cy="{Y(my):.1f}" r="3.4" fill="{mc}"/>')
    return svg_wrap(216, title, "".join(parts))


def svg_timeline(title: str, rows: Sequence[Tuple[str, float, float, float]], t_max: float, x_ticks: Sequence[float]) -> str:
    x0, x1 = 58.0, 326.0
    X = lambda t: x0 + (t / t_max) * (x1 - x0)
    parts: List[str] = []
    for i, (lab, s, e, rep) in enumerate(rows):
        y = 42.0 + i * 54.0
        parts.append(svg_txt(8, y + 3.5, lab, 10.0, "currentColor", 700))
        parts.append(svg_line(x0, y, x1, y, MUTED, 1.3, dash=True))
        parts.append(f'<rect x="{X(s):.1f}" y="{y - 12:.1f}" width="{max(2.0, X(e) - X(s)):.1f}" height="24" rx="4" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}" stroke-width="1.3"/>')
        parts.append(f'<circle cx="{X(0):.1f}" cy="{y:.1f}" r="3.5" fill="{BLUE}"/>')
        parts.append(f'<circle cx="{X(rep):.1f}" cy="{y:.1f}" r="3.8" fill="{ORANGE}"/>')
        parts.append(svg_txt(X(s), y - 17, f"{s:g} s", 10.0, GREEN, 600, "start"))
        parts.append(svg_txt(X(e), y - 17, f"{e:g} s", 10.0, GREEN, 600, "end"))
        parts.append(svg_txt(X(rep), y + 23, f"reply {rep:g}s", 10.0, ORANGE, 600, "middle" if rep < t_max * 0.85 else "end"))
    by = 42.0 + len(rows) * 54.0 - 8.0
    for t in x_ticks:
        parts.append(svg_txt(X(t), by, f"{t:g} s", 10.0, "currentColor", 400, "middle"))
    return svg_wrap(by + 16, title, "".join(parts))


def svg_timeaxis(title: str, lo: float, hi: float, points: Sequence[Tuple[float, str, str]]) -> str:
    x0, x1 = 42.0, 298.0
    X = lambda t: x0 + ((t - lo) / (hi - lo)) * (x1 - x0)
    parts = [svg_line(20, 74, 320, 74, MUTED, 1.5, dash=True)]
    for i, (t, desc, col) in enumerate(points):
        xx = X(t)
        up = (i % 2 == 0)
        ly = 38 if up else 110
        anchor = "start" if xx < 75 else ("end" if xx > 265 else "middle")
        parts.append(f'<circle cx="{xx:.1f}" cy="74" r="4.5" fill="{col}"/>')
        parts.append(svg_line(xx, 74, xx, 50 if up else 96, col, 1.3))
        parts.append(svg_txt(xx, ly - 12 if up else ly + 13, f"{t:+.3g} s", 10.0, col, 700, anchor))
        parts.append(svg_txt(xx, ly, desc, 10.0, "currentColor", 500, anchor))
    return svg_wrap(140, title, "".join(parts))


def validate_svg(path: Path) -> None:
    root = ET.parse(path).getroot()
    titles = [c for c in list(root) if c.tag.endswith("title") and (c.text or "").strip()]
    assert titles, f"{path.name}: missing root <title>"
    vb_w = float(root.attrib["viewBox"].split()[2])
    assert vb_w <= 340.0, f"{path.name}: viewBox width {vb_w} > 340"
    sizes = [
        float(re.match(r"[0-9.]+", el.attrib["font-size"]).group(0))
        for el in root.iter()
        if el.tag.endswith(("text", "tspan")) and "font-size" in el.attrib
    ]
    if sizes:
        assert min(sizes) >= 10.0, f"{path.name}: min font {min(sizes)} < 10.0"


def apply_upgrades(
    md_path: Path,
    img_dir: Path,
    cls_prefix: str,
    svg_gens: dict,
    html_cards: dict,
    text_repls: Sequence[Tuple[str, str]],
) -> None:
    img_dir.mkdir(parents=True, exist_ok=True)
    for fname, fn in svg_gens.items():
        out = img_dir / fname
        out.write_text(fn(), encoding="utf-8")
        validate_svg(out)

    text = md_path.read_text(encoding="utf-8")
    folder_name = img_dir.name
    replaced = 0
    for fname, html_card in html_cards.items():
        pat = re.compile(
            r'```\{raw\} html\n<figure class="'
            + re.escape(cls_prefix)
            + r'-figure"><img src="\.\./_static/images/'
            + re.escape(folder_name)
            + r"/"
            + re.escape(fname)
            + r'"[^>]*></figure>\n```'
        )
        m = pat.search(text)
        assert m, f"{md_path.name}: missing figure block for {fname}"
        text = text[:m.start()] + f"```{{raw}} html\n{html_card}\n```" + text[m.end():]
        replaced += 1

    # Guard: ensure zero literal $...$ in raw HTML we just emitted
    for fname, html_card in html_cards.items():
        assert not re.search(r"\$[^$\n]{1,120}\$", html_card), f"Raw math leaked in {fname}: {html_card[:120]}"

    for old, new in text_repls:
        assert text.count(old) == 1, f"{md_path.name}: expected 1 match for {old!r}, got {text.count(old)}"
        text = text.replace(old, new, 1)

    md_path.write_text(text, encoding="utf-8")

    # Remove retired 900px SVGs
    for fname in html_cards:
        p = img_dir / fname
        if p.exists():
            p.unlink()

    print(f"OK {md_path.name}: {len(svg_gens)} SVGs generated (340px), {replaced} HTML cards, {len(text_repls)} refs updated.")
