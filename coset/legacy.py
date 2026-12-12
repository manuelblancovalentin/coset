"""Where the tool kept things before it was renamed from `proj` to COSET.

Only reading: nothing here writes under a former-name directory. The names
are spelled out because they are the persisted interface a migration has to
find; everything else in the code base uses the current name.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

NAME = "proj"
INSTALL_MARKER = ".proj-install"
# Variables a person could have set for the old tool. The new one ignores
# them (it never reads a former-name variable), so `coset doctor` and
# `coset migrate` name the ones that are still set, with their new spelling.
SETTING_VARIABLES = (
    "HOME", "CACHE_HOME", "CONFIG", "SITE_CONFIG", "SHARED_REGISTRY", "GROUP",
    "PYTHON_MANAGER", "PROJECT_ROOTS", "PROMPT", "PLAIN_PROMPT", "VERBOSE",
    "PYTHON", "GLOBAL_BIN", "GLOBAL_MAN", "GLOBAL_SHARE", "GLOBAL_TLDR",
    "UPGRADE_BASE",
)
# A reference to the former tool in text a person wrote (a hook, an alias, a
# variable's value): the word itself, or one of its `PROJ_...` variables. The
# word "project" is not one.
REFERENCE = re.compile(r"(?<![A-Za-z0-9_])proj(?![A-Za-z0-9_])|PROJ_[A-Z_]+")


def _home() -> Path:
    try:
        return Path.home()
    except (RuntimeError, KeyError):
        return Path("/nonexistent-home")


def home() -> Path:
    """The old home directory (`~/.proj` unless the old variable moved it)."""
    return Path(os.path.expanduser(os.environ.get("PROJ_HOME") or str(_home() / ".proj")))


def config_file() -> Path:
    explicit = os.environ.get("PROJ_CONFIG")
    if explicit:
        return Path(os.path.expanduser(explicit))
    xdg = Path(os.environ.get("XDG_CONFIG_HOME") or _home() / ".config")
    return xdg / "proj" / "config.toml"


def config_dir() -> Path:
    return config_file().parent


def cache_dir() -> Path:
    return Path(
        os.path.expanduser(os.environ.get("PROJ_CACHE_HOME") or str(_home() / ".cache" / "proj"))
    )


def present() -> bool:
    """Whether this person has data from the former tool to migrate."""
    return (home() / "envs").is_dir() or config_file().is_file() or (config_dir() / "projects").is_dir()


def variables_set() -> list[tuple[str, str]]:
    """(old name, new name) for each former-name setting still in the environment."""
    return [
        (f"PROJ_{name}", f"COSET_{name}")
        for name in SETTING_VARIABLES
        if os.environ.get(f"PROJ_{name}")
    ]


def active_session() -> str:
    """The environment a former-name integration holds active in this shell, if any."""
    return os.environ.get("PROJ_ACTIVE", "")
