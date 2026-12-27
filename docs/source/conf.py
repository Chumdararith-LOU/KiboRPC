"""Sphinx configuration for the Kibo-RPC 7th Engineering Handbook."""

project = "Kibo-RPC 7th Engineering Handbook"
author = "KongVong / Chumdararith LOU"
copyright = "2026, Kibo-RPC 7th Team"
release = "0.1"

extensions = [
    "myst_parser",
    "sphinx.ext.mathjax",
    "sphinx_rtd_theme",
    "sphinx_copybutton",
    "sphinx_design",
]

myst_enable_extensions = [
    "amsmath",
    "colon_fence",
    "deflist",
    "dollarmath",
    "fieldlist",
    "html_admonition",
    "html_image",
    "linkify",
    "replacements",
    "smartquotes",
    "tasklist",
]

myst_heading_anchors = 3

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

html_theme = "sphinx_rtd_theme"
html_title = "Kibo-RPC 7th Handbook"
html_static_path = ["_static"]
html_css_files = ["css/custom.css", "module-1.2.css", "module-1.3.css", "module-2.1.css", "module-2.2.css", "module-2.3.css", "module-2.4.css", "module-2.5.css", "module-2.6.css", "module-2.7.css", "module-3.1.css", "module-3.2.css", "module-3.3.css", "module-3.4.css", "module-3.5.css", "module-3.6.css", "module-4.1.css", "module-4.2.css", "module-4.3.css", "module-5.1.css", "module-5.2.css", "module-5.3.css", "module-5.4.css", "module-5.5.css", "module-6.1.css", "module-6.2.css", "module-6.3.css", "module-6.4.css", "module-6.5.css", "module-6.6.css", "module-6.7.css", "module-6.8.css", "module-6.9.css", "part-7.css", "part-8.css", "part-9.css", "css/handbook-theme.css"]
html_js_files = ["javascript/theme-toggle.js"]

html_theme_options = {
    "logo_only": False,
    "prev_next_buttons_location": "bottom",
    "style_external_links": False,
    "style_nav_header_background": "#2980B9",
    "collapse_navigation": False,
    "sticky_navigation": True,
    "navigation_depth": 4,
    "includehidden": True,
    "titles_only": False,
}

html_context = {
    "display_github": True,
    "github_user": "Chumdararith-LOU",
    "github_repo": "KiboRPC",
    "github_version": "docs/handbook",
    "conf_py_path": "/docs/source/",
}
