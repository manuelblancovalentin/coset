"""`coset upgrade`: reinstall coset from its source repository.

Downloads the archive for the configured repository and ref, compares its
version with the installed one, and runs that archive's own install.sh
against this installation with the options the installation was made with.
Configuration, shell startup files, and the optional configuration-menu
runtime are left alone; the previous version is kept for rollback.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

from . import DISTRIBUTION, __version__
from .config import PACKAGE_INSTALL, TOOL_ROOT
from .errors import CosetError

DEFAULT_REPO = "manuelblancovalentin/coset"
DEFAULT_REF = "master"
MARKER = ".coset-install"
# What install.sh replaces; kept in sync with INSTALLED_ITEMS there.
INSTALLED_ITEMS = ("bin", "coset", "shell", "share", "templates", "docs", "README.md", "skills")
PREVIOUS = ".previous"
_REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_REF = re.compile(r"^[A-Za-z0-9_.][A-Za-z0-9_./-]*$")


def _read_toml(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise CosetError(f"cannot read {path}: {exc}") from exc


def settings(ref: str | None = None) -> tuple[str, str]:
    """The repository and ref to upgrade from.

    The command line wins, then COSET_REPO and COSET_REF, then the choice the
    installer recorded in etc/source.toml, then the defaults.
    """
    recorded = _read_toml(TOOL_ROOT / "etc" / "source.toml")
    repo = os.environ.get("COSET_REPO") or recorded.get("repo") or DEFAULT_REPO
    chosen = ref or os.environ.get("COSET_REF") or recorded.get("ref") or DEFAULT_REF
    if not isinstance(repo, str) or not _REPO.fullmatch(repo):
        raise CosetError(f"invalid repository {repo!r}; expected owner/name")
    if not isinstance(chosen, str) or not _REF.fullmatch(chosen) or ".." in chosen:
        raise CosetError(f"invalid ref {chosen!r}")
    return repo, chosen


def archive_url(repo: str, ref: str) -> str:
    base = os.environ.get("COSET_UPGRADE_BASE", "https://github.com").rstrip("/")
    return f"{base}/{repo}/archive/{urllib.parse.quote(ref, safe='/')}.tar.gz"


def _download(url: str, destination: Path) -> None:
    try:
        with urllib.request.urlopen(url, timeout=60) as response, destination.open("wb") as out:
            shutil.copyfileobj(response, out)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise CosetError(
                f"{url} was not found: check the repository and ref (a private repository "
                "cannot be downloaded without credentials)"
            ) from exc
        raise CosetError(f"cannot download {url}: HTTP {exc.code}") from exc
    except (urllib.error.URLError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        raise CosetError(f"cannot download {url}: {reason}") from exc


def _extract(archive: Path, destination: Path) -> Path:
    destination.mkdir(parents=True)
    try:
        with tarfile.open(archive) as bundle:
            if hasattr(tarfile, "data_filter"):
                bundle.extractall(destination, filter="data")
            else:
                root = destination.resolve()
                for member in bundle.getmembers():
                    target = (destination / member.name).resolve()
                    if (
                        member.issym()
                        or member.islnk()
                        or (target != root and root not in target.parents)
                    ):
                        raise CosetError(f"refusing unsafe archive member {member.name!r}")
                bundle.extractall(destination)
    except tarfile.TarError as exc:
        raise CosetError(f"the downloaded file is not a valid archive: {exc}") from exc
    entries = list(destination.iterdir())
    if len(entries) != 1 or not entries[0].is_dir():
        raise CosetError("the downloaded archive does not have the expected layout")
    return entries[0]


def _version_of(source: Path) -> str:
    try:
        text = (source / "coset" / "__init__.py").read_text()
    except OSError as exc:
        raise CosetError("the downloaded archive is not a coset source tree") from exc
    match = re.search(r'^__version__\s*=\s*"([^"]+)"', text, re.M)
    if not match:
        raise CosetError("cannot read the version of the downloaded archive")
    return match.group(1)


def _numbers(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version))


def _package_manager_hint() -> str:
    """How the Python package manager that installed coset upgrades it, judged from where the
    environment lives; the other managers' commands follow."""
    prefix = sys.prefix.replace(os.sep, "/")
    if "/pipx/" in prefix:
        first = f"pipx upgrade {DISTRIBUTION}"
    elif "/uv/tools/" in prefix:
        first = f"uv tool upgrade {DISTRIBUTION}"
    else:
        first = f"python -m pip install --upgrade {DISTRIBUTION}"
    others = [
        c
        for c in (
            f"pipx upgrade {DISTRIBUTION}",
            f"uv tool upgrade {DISTRIBUTION}",
            f"python -m pip install --upgrade {DISTRIBUTION}",
        )
        if c != first
    ]
    return f"`{first}` (or, if another tool installed it: " + ", ".join(f"`{c}`" for c in others) + ")"


def _require_installation() -> None:
    if (TOOL_ROOT / ".git").exists():
        raise CosetError(
            f"{TOOL_ROOT} is a git checkout, not an installation made by install.sh; "
            "update it with `git pull`"
        )
    if PACKAGE_INSTALL:
        raise CosetError(
            f"coset is installed as the Python package {DISTRIBUTION}, so the tool that installed "
            f"it upgrades it, not `coset upgrade`: {_package_manager_hint()}"
        )
    if not (TOOL_ROOT / MARKER).is_file():
        raise CosetError(
            f"{TOOL_ROOT} was not installed by install.sh, so it cannot be upgraded in place"
        )


def _installer_options() -> list[str]:
    """Reuse the choices the installation was made with."""
    site = _read_toml(TOOL_ROOT / "etc" / "config.toml")
    if site.get("shared_registry") and site.get("group"):
        return ["--mode", "shared", "--group", str(site["group"])]
    return ["--mode", "private"]


def _keep_previous() -> Path:
    previous = TOOL_ROOT / PREVIOUS
    if previous.exists():
        shutil.rmtree(previous)
    previous.mkdir()
    for item in (*INSTALLED_ITEMS, MARKER):
        source = TOOL_ROOT / item
        if source.is_dir():
            shutil.copytree(source, previous / item, symlinks=True)
        elif source.exists():
            shutil.copy2(source, previous / item)
    return previous


def _confirm(question: str) -> bool:
    try:
        answer = input(f"{question} [y/N]: ")
    except EOFError:
        return False
    return answer.strip().lower() in {"y", "yes"}


def run(*, ref: str | None = None, check: bool = False, yes: bool = False, force: bool = False) -> int:
    _require_installation()
    repo, chosen = settings(ref)
    url = archive_url(repo, chosen)
    installed = __version__
    with tempfile.TemporaryDirectory(prefix="coset-upgrade.") as work:
        print(f"Checking {repo}@{chosen} …")
        archive = Path(work) / "coset.tar.gz"
        _download(url, archive)
        source = _extract(archive, Path(work) / "src")
        available = _version_of(source)

        newer = _numbers(available) > _numbers(installed)
        same = available == installed
        if check:
            if newer:
                print(f"coset {installed} is installed; {available} is available from {repo}@{chosen}.")
                print("Run `coset upgrade` to install it.")
                return 1
            print(f"coset {installed} is up to date with {repo}@{chosen} ({available}).")
            return 0
        if same and not force:
            print(f"coset {installed} is already up to date with {repo}@{chosen}. Use --force to reinstall it.")
            return 0
        if not same and not newer and not force:
            raise CosetError(
                f"installed coset {installed} is newer than {available} from {repo}@{chosen}; "
                "use --force to downgrade"
            )
        if not os.access(TOOL_ROOT, os.W_OK):
            raise CosetError(
                f"cannot write {TOOL_ROOT}; run `sudo {TOOL_ROOT}/bin/coset upgrade` "
                "(sudo needs the full path)"
            )

        print(f"Upgrade coset {installed} -> {available} in {TOOL_ROOT} from {repo}@{chosen}")
        if not yes:
            if not sys.stdin.isatty():
                raise CosetError("refusing to upgrade without confirmation; pass --yes")
            if not _confirm("Proceed?"):
                print("Nothing changed.")
                return 1

        installer = source / "install.sh"
        if not installer.is_file():
            raise CosetError("the downloaded archive has no install.sh")
        previous = _keep_previous()
        command = [
            "sh",
            str(installer),
            "--yes",
            "--prefix",
            str(TOOL_ROOT),
            *_installer_options(),
            "--no-init",
            "--no-system-init",
            "--no-install-deps",
        ]
        environment = {**os.environ, "COSET_REPO": repo, "COSET_REF": chosen}
        completed = subprocess.run(command, env=environment, check=False)
        if completed.returncode:
            raise CosetError(
                "the installer failed; the previous version is in "
                f"{previous}. Copy its contents back over {TOOL_ROOT}, or run `coset upgrade` again"
            )
        launcher = str(TOOL_ROOT / "bin" / "coset")
    print(f"Previous version kept in {previous} (copy its contents back over {TOOL_ROOT} to roll back).")
    subprocess.run([launcher, "--version"], check=False)
    print("Open a new shell to load the updated shell integration and completion.")
    return 0
