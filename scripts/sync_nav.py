#!/usr/bin/env python3
"""Sync the nav block in zensical.toml with docs/doc/en/.

Reads configuration from nav_config.toml (repository root), scans
docs/doc/en/ as the source of truth, regenerates the nav block in
zensical.toml for all languages, and creates empty .md placeholder
files in other languages for any new pages.

Usage:
    python scripts/sync_nav.py
"""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

# --- Configuration -----------------------------------------------------------

CONFIG_FILE = Path("nav_config.toml")
DOCS_DIR = Path("docs/doc")
TOML_FILE = Path("zensical.toml")
SOURCE_LANG = "en"


def load_config() -> dict:
    with open(CONFIG_FILE, "rb") as f:
        return tomllib.load(f)


# --- Logic -------------------------------------------------------------------

def scan_source_files(exclude: set[str]) -> dict[str, list[str]]:
    """Group .md files in docs/doc/en/ by numeric prefix.

    Returns:
        Dict mapping prefix to filenames, e.g. {"2": ["2.1.-Installation.md", ...]}
    """
    groups: dict[str, list[str]] = {}
    for f in sorted((DOCS_DIR / SOURCE_LANG).glob("*.md")):
        if f.name in exclude or f.name == "index.md":
            continue
        m = re.match(r"^(\d+)\.", f.name)
        if m:
            groups.setdefault(m.group(1), []).append(f.name)
    return groups


def build_nav(config: dict, groups: dict[str, list[str]]) -> str:
    """Build the complete nav TOML block."""
    full_langs = config["full_languages"]
    minimal_langs = config.get("minimal", {})

    lines = [
        "nav = [",
        '\t{"Home" = "index.md"},',
        '\t{"Blog" = "blog/index.md"},',
        '\t{"Documentation" = "doc/index.md"},',
        '\t{"Resources" = ["ressources.md", "videos.md", "using.md"]},',
        '\t{"Team" = "about.md"},',
        '\t{"Community" = "community.md"},',
    ]

    for lang in full_langs:
        lang_config = config.get(lang, {})
        index_title = lang_config.get("index", "Overview")

        lines.append(f'\t{{"{lang}" = [')
        lines.append(f'\t\t{{"{index_title}" = "doc/{lang}/index.md"}},')

        for prefix in sorted(groups):
            files = groups[prefix]
            title = lang_config.get(prefix, f"Section {prefix}")
            lines.append(f'\t\t{{"{title}" = [')
            for i, fname in enumerate(files):
                comma = "," if i < len(files) - 1 else ""
                lines.append(f'\t\t\t"doc/{lang}/{fname}"{comma}')
            lines.append("\t\t]},")

        lines.append("\t]},")

    for lang, title in minimal_langs.items():
        lines.append(f'\t{{"{lang}" = [{{"{title}" = "doc/{lang}/index.md"}}]}},')

    lines.append("]")
    return "\n".join(lines)


def main() -> None:
    config = load_config()
    full_langs = config["full_languages"]
    exclude = set(config.get("exclude", []))

    groups = scan_source_files(exclude)
    all_files = [f for files in groups.values() for f in files] + ["index.md"]

    # 1. Create empty placeholder files in other languages
    for lang in full_langs:
        if lang == SOURCE_LANG:
            continue
        for fname in all_files:
            target = DOCS_DIR / lang / fname
            if not target.exists():
                target.write_text("", encoding="utf-8")
                print(f"  + Created: {target}")

    # 2. Regenerate the nav block in zensical.toml
    content = TOML_FILE.read_text(encoding="utf-8")
    new_nav = build_nav(config, groups)
    pattern = re.compile(r"nav = \[.*?\n\]", re.DOTALL)
    match = pattern.search(content)
    if not match:
        sys.exit("ERROR: nav block not found in zensical.toml")

    new_content = content[:match.start()] + new_nav + content[match.end():]
    if new_content != content:
        TOML_FILE.write_text(new_content, encoding="utf-8")
        print("✓ zensical.toml updated")
    else:
        print("✓ Already in sync")


if __name__ == "__main__":
    main()
