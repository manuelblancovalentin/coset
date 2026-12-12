"""The block `coset init` keeps in a shell startup file, and the one it replaces.

The tool owns exactly the text between its two markers. A file written by the
tool's former name (`proj`) carries the same block under older markers; it is
the tool's too, so `coset init` replaces it, and nothing else in the file is
ever touched.
"""
from __future__ import annotations

import re

BEGIN = "# >>> coset initialize >>>"
END = "# <<< coset initialize <<<"
# The markers written before the tool was renamed (spelled out on purpose:
# this is the one place that has to name the former tool).
LEGACY_BEGIN = "# >>> proj initialize >>>"
LEGACY_END = "# <<< proj initialize <<<"


def _pattern(begin: str, end: str) -> "re.Pattern[str]":
    return re.compile(r"\n?" + re.escape(begin) + r".*?" + re.escape(end) + r"\n?", re.S)


CURRENT_BLOCK = _pattern(BEGIN, END)
LEGACY_BLOCK = _pattern(LEGACY_BEGIN, LEGACY_END)


def has_legacy(text: str) -> bool:
    return LEGACY_BLOCK.search(text) is not None


def has_current(text: str) -> bool:
    return CURRENT_BLOCK.search(text) is not None


def block(adapter: str, executable: str | None = None) -> str:
    """The block for an adapter path that is already shell-quoted. A package
    installation also names the installed command (shell-quoted), which the
    adapter then calls instead of looking for bin/coset beside itself."""
    export = f"    export COSET_EXECUTABLE={executable}\n" if executable else ""
    return (
        f"{BEGIN}\n"
        "# Managed by `coset init`; edits inside this block are replaced.\n"
        f"if [ -r {adapter} ]; then\n"
        f"{export}"
        f"    . {adapter}\n"
        "fi\n"
        f"{END}"
    )


def rewrite(original: str, adapter: str, reverse: bool, executable: str | None = None) -> str:
    """`original` with the tool's block (and its former-name block) replaced
    by the current one, or removed when `reverse`. Other text is untouched."""
    updated = LEGACY_BLOCK.sub("\n", original)
    updated = CURRENT_BLOCK.sub("\n", updated).rstrip("\n")
    if not reverse:
        new = block(adapter, executable)
        updated = f"{updated}\n\n{new}" if updated else new
    return updated + "\n" if updated else ""
