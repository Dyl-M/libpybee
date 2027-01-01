"""Sphinx configuration for the libpybee documentation."""

# -- Project information -----------------------------------------------------

project = "libpybee"
author = "Dylan Monfret"
# Sphinx replaces %Y with the build year
# noinspection PyShadowingBuiltins
copyright = "2024-%Y, Dylan Monfret @Dyl-M"

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx_autodoc_typehints",
    "sphinx_copybutton",
    "myst_parser",
]

templates_path = ["_templates"]

# -- Options for autodoc -----------------------------------------------------

autodoc_member_order = "bysource"
autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
}
autodoc_typehints = "signature"
autodoc_class_signature = "separated"

# -- Options for Napoleon (Google-style docstrings) --------------------------

napoleon_google_docstring = True
napoleon_numpy_docstring = False

# -- Options for sphinx-autodoc-typehints ------------------------------------

typehints_defaults = "braces"
always_use_bars_union = True

# -- Options for MyST (Markdown support) -------------------------------------

myst_enable_extensions = [
    "colon_fence",
    "deflist",
]

# -- Options for intersphinx -------------------------------------------------

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}

# -- Options for HTML output -------------------------------------------------

html_theme = "furo"
html_title = "libpybee"
html_static_path = ["_static"]
html_favicon = "_static/libpybee-logo.svg"

# Brand palette from the libpybee logo: ink #1E2129, honey #FFC105
html_theme_options = {
    "source_repository": "https://github.com/Dyl-M/libpybee",
    "source_branch": "main",
    "source_directory": "_docs/sphinx/",
    "light_css_variables": {
        "color-brand-primary": "#1E2129",
        "color-brand-content": "#8A6100",
        "color-sidebar-brand-text": "#1E2129",
        "color-sidebar-link-text--top-level": "#1E2129",
        "color-link": "#8A6100",
        "color-link--hover": "#1E2129",
    },
    "dark_css_variables": {
        "color-brand-primary": "#FFC105",
        "color-brand-content": "#FFD54F",
        "color-sidebar-brand-text": "#FFC105",
        "color-sidebar-link-text--top-level": "#FFC105",
        "color-link": "#FFD54F",
        "color-link--hover": "#FFC105",
    },
}

html_sidebars = {
    "**": [
        "sidebar/brand.html",
        "sidebar/search.html",
        "sidebar/scroll-start.html",
        "sidebar/navigation.html",
        "sidebar/scroll-end.html",
    ],
}

# -- Source file suffixes ----------------------------------------------------

source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}
