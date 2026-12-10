"""`standards template`: list or print a kit template, preferring the repo's copy."""
from __future__ import annotations

from pathlib import Path

from standards.payload import payload_root

TEMPLATES_DIR = "docs/templates"
_SUFFIXES = ("-template.md", ".md.template", ".md")
_NOT_TEMPLATES = {"README.md"}


def _name(filename: str) -> str:
    for suffix in _SUFFIXES:
        if filename.endswith(suffix):
            return filename[: -len(suffix)]
    return filename


def template_files() -> dict[str, str]:
    """Template name -> filename, for every top-level markdown template the kit ships."""
    base = payload_root() / TEMPLATES_DIR
    return {
        _name(p.name): p.name
        for p in sorted(base.iterdir())
        if p.is_file() and p.name not in _NOT_TEMPLATES and ".md" in p.name
    }


def read_template(name: str, target: Path) -> str:
    """The template's text: the repo's own copy if it has one, else the kit's.

    Raises KeyError for an unknown name.
    """
    filename = template_files()[name]
    local = target / TEMPLATES_DIR / filename
    source = local if local.is_file() else payload_root() / TEMPLATES_DIR / filename
    return source.read_text(encoding="utf-8")
