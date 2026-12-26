#!/usr/bin/env python3
"""Integrate, validate, and build a Kibo-RPC Sphinx module zip package.

Usage:
    python3 docs/tools/integrate_module.py archives/docs/KiboRPC_Module_X.Y_Sphinx_Pilot_Reworked.zip
    python3 docs/tools/integrate_module.py <path/to/module.zip> --skip-build
"""
import argparse
import html.parser
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DOCS_ROOT = REPO_ROOT / "docs"
CONF_PY = DOCS_ROOT / "source" / "conf.py"


class _LinkChecker(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if tag in ("img", "iframe", "script") and k == "src" and v:
                self.refs.append((tag, v))
            elif tag == "link" and k == "href" and v:
                self.refs.append((tag, v))


def run(cmd, cwd=None, label=None):
    if label:
        print(f"\n==> {label}")
    result = subprocess.run(cmd, cwd=cwd, text=True)
    if result.returncode != 0:
        sys.exit(f"FAILED ({result.returncode}): {' '.join(str(c) for c in cmd)}")


def find_sphinx_build():
    venv_bin = pathlib.Path("/tmp/krpc-sphinx-venv/bin/sphinx-build")
    if venv_bin.is_file():
        return str(venv_bin)
    found = shutil.which("sphinx-build")
    if found:
        return found
    return None


def detect_module(names):
    """Return (part_dir, module_id, css_name) from zip entry names."""
    md_pat = re.compile(r"^docs/source/(part-[^/]+)/(module-\d+\.\d+)\.md$")
    found = []
    for n in names:
        m = md_pat.match(n)
        if m:
            found.append((m.group(1), m.group(2)))
    if len(found) != 1:
        sys.exit(f"Expected exactly 1 primary module-*.md in zip, found: {found}")
    part_dir, mod_id = found[0]
    css_name = f"{mod_id}.css" if f"docs/source/_static/{mod_id}.css" in names else None
    return part_dir, mod_id, css_name


def register_css(css_name):
    if not css_name:
        return False
    text = CONF_PY.read_text(encoding="utf-8")
    if f'"{css_name}"' in text or f"'{css_name}'" in text:
        print(f"    conf.py: {css_name} already registered")
        return False
    m = re.search(r"^(html_css_files\s*=\s*\[)(.*?)(\])", text, re.M | re.S)
    if not m:
        sys.exit("Could not locate html_css_files list in docs/source/conf.py")
    inner = m.group(2).rstrip()
    sep = ", " if inner.strip() else ""
    replacement = f'{m.group(1)}{inner}{sep}"{css_name}"{m.group(3)}'
    CONF_PY.write_text(text[: m.start()] + replacement + text[m.end() :], encoding="utf-8")
    print(f"    conf.py: appended {css_name}")
    return True


def register_toctree(part_dir, mod_id):
    index_md = DOCS_ROOT / "source" / part_dir / "index.md"
    if not index_md.is_file():
        print(f"    WARN: {index_md} not found; add {mod_id} to toctree manually.")
        return False
    text = index_md.read_text(encoding="utf-8")
    # Remove any obsolete companion entry for this module
    companion = f"{mod_id}-visual-companion"
    lines = text.splitlines()
    changed = False
    if companion in [l.strip() for l in lines]:
        lines = [l for l in lines if l.strip() != companion]
        changed = True
        print(f"    {part_dir}/index.md: removed obsolete {companion}")
    if mod_id in [l.strip() for l in lines]:
        if changed:
            index_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"    {part_dir}/index.md: {mod_id} already listed")
        return changed
    # Append inside the ```{toctree} block before its closing ```
    out = []
    in_toc = False
    inserted = False
    for line in lines:
        if line.strip().startswith("```{toctree}"):
            in_toc = True
            out.append(line)
        elif in_toc and line.strip() == "```" and not inserted:
            out.append(mod_id)
            out.append(line)
            in_toc = False
            inserted = True
        else:
            out.append(line)
    if not inserted:
        sys.exit(f"Could not find toctree block in {index_md}")
    index_md.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"    {part_dir}/index.md: added {mod_id}")
    return True


def audit_html(part_dir, mod_id, css_name):
    html_root = DOCS_ROOT / "build" / "html"
    page = html_root / part_dir / f"{mod_id}.html"
    if not page.is_file():
        sys.exit(f"Built page missing: {page}")
    content = page.read_text(encoding="utf-8")
    lc = _LinkChecker()
    lc.feed(content)
    broken = []
    local = 0
    for tag, ref in lc.refs:
        if ref.startswith(("http://", "https://", "//")):
            continue
        clean = ref.split("?", 1)[0].split("#", 1)[0]
        if not clean:
            continue
        local += 1
        if not (page.parent / clean).resolve().is_file():
            broken.append((tag, ref))
    svgs = sum(1 for t, r in lc.refs if t == "img" and r.endswith(".svg"))
    jpgs = sum(1 for t, r in lc.refs if t == "img" and r.endswith(".jpg"))
    iframes = sum(1 for t, _ in lc.refs if t == "iframe")
    idx = (html_root / "searchindex.js").read_text(encoding="utf-8").lower()
    print(f"\n==> Audit: {part_dir}/{mod_id}.html ({len(content):,} B)")
    print(f"    Local refs: {local} checked, {len(broken)} broken")
    for tag, ref in broken:
        print(f"      BROKEN <{tag}>: {ref}")
    print(f"    SVGs: {svgs} | JPEGs: {jpgs} | iframes: {iframes}")
    if css_name:
        print(f"    {css_name} loaded: {css_name in content}")
    print(f"    Indexed in searchindex.js: {f'{part_dir}/{mod_id}' in idx}")
    if broken:
        sys.exit("Audit failed: broken local references found.")


def main():
    parser = argparse.ArgumentParser(description="Integrate and build a Kibo-RPC Sphinx module zip.")
    parser.add_argument("zip_path", help="Path to the module .zip package")
    parser.add_argument("--skip-build", action="store_true", help="Skip sphinx-build and HTML audit")
    args = parser.parse_args()

    zpath = pathlib.Path(args.zip_path).resolve()
    if not zpath.is_file():
        sys.exit(f"Zip not found: {zpath}")

    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        part_dir, mod_id, css_name = detect_module(names)
        print(f"==> Detected {mod_id} in {part_dir} (css: {css_name or 'none'})")

        with tempfile.TemporaryDirectory(prefix=f"krpc-{mod_id}-") as tmp:
            tmp_path = pathlib.Path(tmp)
            z.extractall(tmp_path)

            val_py = tmp_path / "tools" / "validate_package.py"
            if val_py.is_file():
                run([sys.executable, str(val_py)], label="Pre-integration validate_package.py")

            val_js = tmp_path / "tools" / "validate_widgets.js"
            if val_js.is_file() and shutil.which("node"):
                run(["node", str(val_js)], label="Pre-integration validate_widgets.js")

            sha_file = tmp_path / "SHA256SUMS"
            if sha_file.is_file() and shutil.which("shasum"):
                run(["shasum", "-a", "256", "-c", "SHA256SUMS"], cwd=tmp_path, label="Verify SHA256SUMS")

        print(f"\n==> Copying {mod_id} files verbatim into docs/")
        for sub in ("images", "interactive", "visuals"):
            for base in (DOCS_ROOT / "source" / "_static", DOCS_ROOT / "build" / "html" / "_static"):
                old_dir = base / sub / mod_id
                if old_dir.is_dir():
                    shutil.rmtree(old_dir)
        old_tools = DOCS_ROOT / "tools" / mod_id
        if old_tools.is_dir():
            shutil.rmtree(old_tools)
        for old_comp in (
            DOCS_ROOT / "source" / part_dir / f"{mod_id}-visual-companion.md",
            DOCS_ROOT / "build" / "html" / part_dir / f"{mod_id}-visual-companion.html",
        ):
            if old_comp.exists():
                old_comp.unlink()

        copied = 0
        for name in names:
            if name.endswith("/"):
                continue
            if name.startswith("docs/source/"):
                dest = REPO_ROOT / name
            elif name.startswith("tools/"):
                dest = DOCS_ROOT / "tools" / mod_id / name[len("tools/") :]
            else:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(name))
            copied += 1
        print(f"    Copied {copied} files.")

    register_css(css_name)
    register_toctree(part_dir, mod_id)

    if not args.skip_build:
        sphinx_bin = find_sphinx_build()
        if not sphinx_bin:
            sys.exit("sphinx-build not found. Create /tmp/krpc-sphinx-venv or activate your Sphinx venv.")
        run(
            [sphinx_bin, "-b", "html", "-W", "--keep-going", str(DOCS_ROOT / "source"), str(DOCS_ROOT / "build" / "html")],
            cwd=REPO_ROOT,
            label="Strict Sphinx HTML build",
        )
        audit_html(part_dir, mod_id, css_name)

    num = mod_id.replace("module-", "")
    print("\n==> Ready to commit & push:")
    print(f'    git add docs/source/ docs/tools/{mod_id}/')
    print(f'    git commit -m "Add Module {num}: <SHORT_TITLE>"')
    print("    git push origin docs/handbook")
    print("\n==> Then on rith-Vivobook:")
    print("    cd ~/Documents/KiboRPC && git pull origin docs/handbook && sphinx-build -b html -W --keep-going docs/source /var/www/kiborpc-docs")


if __name__ == "__main__":
    main()
