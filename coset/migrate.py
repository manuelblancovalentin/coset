"""`coset migrate`: carry a person's data over from the tool's former name.

Before COSET the tool was called `proj` and kept its data in `~/.proj/`,
`~/.config/proj/` and `~/.cache/proj/`. Migration is a **copy**, never a move:

* the old directories are not touched, so a shell opened before the rename can
  still leave its environment with the old code (the old adapter reads them);
* it is a dry run unless `--apply` is given, and it says what it would do;
* when both sides hold a different file of the same name it stops
  (`--conflicts abort`, the default), or keeps the new one (`skip`) or the old
  one (`replace`, the new one is backed up first);
* every change is recorded in `<coset home>/migrations/<id>/manifest.json`,
  with a backup of what it replaced, and `--rollback` undoes exactly that;
* run again, it finds everything equal and changes nothing.

What is copied: the user configuration file, the person's own settings for
single environments, the private registry (when it is the default one inside
the old home), and the 0.9.0 override files. What is rewritten: only the block
`coset init` owns in a startup file. What is only reported: references to the
former tool inside hooks, aliases and variables (never edited), variables of
the old name that are still set, and the old cache (the new one rebuilds).
Shared registries and site configuration belong to the site and are not
touched.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import time
from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.9, 3.10
    import tomli as tomllib

from . import __version__, legacy, startup
from .config import TOOL_ROOT, Config
from .errors import CosetError

POLICIES = ("abort", "skip", "replace")
MANIFEST = "manifest.json"
TEMPORARY = ".coset-migrating"


@dataclass
class Step:
    action: str  # mkdir | copy | link | same | conflict | skip | replace
    dest: Path
    source: Path | None = None
    mode: int = 0o644
    gid: int = -1
    target: str = ""  # a link's target


@dataclass
class StartupFile:
    path: Path
    action: str  # replace | already
    adapter: str = ""
    legacy_root: str = ""


@dataclass
class Plan:
    steps: list[Step] = field(default_factory=list)
    startup: list[StartupFile] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)

    @property
    def conflicts(self) -> list[Step]:
        return [step for step in self.steps if step.action == "conflict"]

    @property
    def pending(self) -> bool:
        return any(s.action in {"mkdir", "copy", "link"} for s in self.steps) or any(
            f.action == "replace" for f in self.startup
        )


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _order(entries: list[Path]) -> list[Path]:
    # An environment's document last, so a reader never sees it without its files.
    return sorted(entries, key=lambda p: (p.name == "project.toml", p.name))


def _walk(source: Path, dest: Path, steps: list[Step]) -> None:
    """Steps that make `dest` hold what `source` holds (a file or a directory)."""
    info = source.lstat()
    if stat.S_ISLNK(info.st_mode):
        target = os.readlink(source)
        if dest.is_symlink():
            steps.append(Step("same" if os.readlink(dest) == target else "conflict", dest, source, target=target))
        elif dest.exists():
            steps.append(Step("conflict", dest, source, target=target))
        else:
            steps.append(Step("link", dest, source, target=target))
    elif stat.S_ISDIR(info.st_mode):
        if dest.is_symlink() or (dest.exists() and not dest.is_dir()):
            steps.append(Step("conflict", dest, source))
            return
        if not dest.exists():
            steps.append(Step("mkdir", dest, source, mode=stat.S_IMODE(info.st_mode), gid=info.st_gid))
        for child in _order(list(source.iterdir())):
            _walk(child, dest / child.name, steps)
    elif stat.S_ISREG(info.st_mode):
        mode, gid = stat.S_IMODE(info.st_mode), info.st_gid
        if dest.is_symlink() or dest.is_dir():
            steps.append(Step("conflict", dest, source, mode, gid))
        elif not dest.exists():
            steps.append(Step("copy", dest, source, mode, gid))
        elif dest.read_bytes() == source.read_bytes():
            steps.append(Step("same", dest, source, mode, gid))
        else:
            steps.append(Step("conflict", dest, source, mode, gid))
    # sockets, devices and the like are not data of this tool: ignored


def _default_registry() -> Path | None:
    """The old private registry, when it is the default one inside the old home
    (a registry the old configuration moved elsewhere is not ours to copy)."""
    home = legacy.home()
    registry = home / "envs"
    if os.environ.get("PROJ_HOME"):
        return registry
    path = legacy.config_file()
    if path.is_file():
        try:
            with path.open("rb") as handle:
                raw = tomllib.load(handle).get("registry")
        except (OSError, tomllib.TOMLDecodeError):
            raw = None
        if isinstance(raw, str) and raw:
            chosen = Path(os.path.expandvars(os.path.expanduser(raw)))
            if chosen.resolve() != registry.resolve():
                return None
    return registry


def _scan_references(documents: list[Path]) -> list[str]:
    found: list[str] = []

    def visit(value: object, where: str) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                visit(item, f"{where}.{key}" if where else str(key))
        elif isinstance(value, list):
            for index, item in enumerate(value):
                visit(item, f"{where}[{index}]")
        elif isinstance(value, str) and legacy.REFERENCE.search(value):
            found.append(f"{where}: {value}")

    for document in documents:
        try:
            with document.open("rb") as handle:
                data = tomllib.load(handle)
        except (OSError, tomllib.TOMLDecodeError):
            continue
        data.get("project", {}).pop("name", None)
        data.get("project", {}).pop("description", None)
        before = len(found)
        visit(data, "")
        for index in range(before, len(found)):
            found[index] = f"{document.parent.name}: {found[index]}"
    return found


def _startup_candidates(extra: list[str]) -> list[Path]:
    if extra:
        return [Path(item).expanduser() for item in extra]
    home = legacy._home()
    return [Path(os.environ.get("ZDOTDIR", home)) / ".zshrc", home / ".bashrc"]


def collect(config: Config, rc_files: list[str] | None = None, with_startup: bool = True) -> Plan:
    plan = Plan()
    old_home, old_config = legacy.home(), legacy.config_dir()
    new_config = config.user_config_dir or (config.coset_home / "config")
    if old_home.resolve() == config.coset_home.resolve() or old_config.resolve() == new_config.resolve():
        raise CosetError("the former and the current directories are the same; nothing to migrate")

    # The configuration file and the person's settings for single environments.
    config_file = legacy.config_file()
    if config_file.is_file():
        _walk(config_file, new_config / "config.toml", plan.steps)
    if (old_config / "projects").is_dir():
        _walk(old_config / "projects", new_config / "projects", plan.steps)
    # The private registry.
    registry = _default_registry()
    if registry is None:
        plan.notes.append(
            "your old configuration moves the registry elsewhere; it stays where it is, and the "
            "copied configuration keeps pointing at it"
        )
    elif registry.is_dir():
        _walk(registry, config.registry, plan.steps)
        plan.references = _scan_references(sorted(registry.glob("*/project.toml")))
    # Overrides written by 0.9.0, folded in by the next write of a person's settings.
    if (old_home / "overrides").is_dir():
        _walk(old_home / "overrides", config.coset_home / "overrides", plan.steps)

    if with_startup:
        for path in _startup_candidates(rc_files or []):
            try:
                real = path.resolve()
                text = real.read_text() if real.is_file() else ""
            except OSError:
                continue
            if startup.has_legacy(text):
                found = startup.LEGACY_BLOCK.search(text)
                kind = re.search(r"init\.(zsh|bash)", found.group(0)) if found else None
                shell = kind.group(1) if kind else ("zsh" if "zsh" in path.name else "bash")
                old_adapter = re.search(r"\.\s+(\S+/shell/init\.(?:zsh|bash))", found.group(0)) if found else None
                plan.startup.append(
                    StartupFile(
                        real,
                        "replace",
                        shlex.quote(str(TOOL_ROOT / "shell" / f"init.{shell}")),
                        str(Path(old_adapter.group(1).strip("'\"")).parent.parent) if old_adapter else "",
                    )
                )
            elif startup.has_current(text):
                plan.startup.append(StartupFile(real, "already"))

    names = [f"{old}  ->  {new}" for old, new in legacy.variables_set()]
    if names:
        plan.notes.append(
            "variables of the old name are still set and are ignored; rename them: " + "; ".join(names)
        )
    if legacy.active_session():
        plan.notes.append(
            f"this shell holds the environment {legacy.active_session()!r} of the old tool; "
            "leave it with `proj deactivate` (from the old installation) in the shell that activated it"
        )
    if legacy.cache_dir().is_dir():
        plan.notes.append(f"{legacy.cache_dir()} is left as it is; coset builds its own cache")
    return plan


def _resolve_conflicts(plan: Plan, policy: str) -> None:
    if policy not in POLICIES:
        raise CosetError(f"--conflicts must be one of: {', '.join(POLICIES)}")
    for step in plan.conflicts:
        if policy == "skip":
            step.action = "skip"
        elif policy == "replace":
            step.action = "replace"


def describe(plan: Plan, config: Config) -> list[str]:
    lines: list[str] = []
    counts: dict[str, int] = {}
    for step in plan.steps:
        counts[step.action] = counts.get(step.action, 0) + 1
        if step.action != "same":
            verb = {
                "mkdir": "create ", "copy": "copy   ", "link": "link   ",
                "conflict": "CONFLICT", "skip": "skip   ", "replace": "replace",
            }[step.action]
            lines.append(f"  {verb} {step.dest}" + (f"   (from {step.source})" if step.action in {"copy", "replace"} else ""))
    for entry in plan.startup:
        if entry.action == "replace":
            lines.append(f"  rewrite {entry.path}: replace the old block with the coset one")
            if entry.legacy_root:
                lines.append(f"          (it loaded the old tool from {entry.legacy_root}, which stays in place)")
        else:
            lines.append(f"  startup {entry.path}: already has the coset block")
    summary = ", ".join(f"{n} {a}" for a, n in sorted(counts.items())) or "nothing found"
    lines.append(f"  [{summary}]")
    for note in plan.notes:
        lines.append(f"  note: {note}")
    if plan.references:
        lines.append(
            f"  note: {len(plan.references)} setting(s) in your environments mention the former tool; "
            "they are copied as written, check them:"
        )
        lines.extend(f"        {item}" for item in plan.references[:20])
        if len(plan.references) > 20:
            lines.append(f"        ... and {len(plan.references) - 20} more")
    return lines


# --- applying -------------------------------------------------------------------


def _migrations(config: Config) -> Path:
    return config.coset_home / "migrations"


def _write_manifest(path: Path, manifest: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(MANIFEST + ".tmp")
    temporary.write_text(json.dumps(manifest, indent=2) + "\n")
    os.chmod(temporary, 0o600)
    temporary.replace(path)


def _copy_file(source: Path, dest: Path, mode: int, gid: int) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    temporary = dest.with_name(f".{dest.name}{TEMPORARY}")
    shutil.copyfile(source, temporary)
    os.chmod(temporary, mode)
    if gid >= 0:
        try:
            os.chown(temporary, -1, gid)
        except OSError:
            pass  # a group the person is not in: the file stays in theirs
    os.replace(temporary, dest)


def apply(config: Config, plan: Plan, policy: str) -> str | None:
    """Make the changes of `plan`; return the migration's id, or None when there
    was nothing to do."""
    _resolve_conflicts(plan, policy)
    if plan.conflicts:
        raise CosetError(
            f"{len(plan.conflicts)} file(s) differ on both sides; nothing was changed. "
            "Choose with --conflicts skip (keep the coset file) or --conflicts replace "
            "(use the old one; the coset file is backed up first):\n"
            + "\n".join(f"  {step.dest}" for step in plan.conflicts)
        )
    work = [s for s in plan.steps if s.action in {"mkdir", "copy", "link", "replace"}]
    rewrites = [f for f in plan.startup if f.action == "replace"]
    if not work and not rewrites:
        return None

    stamp = time.strftime("%Y%m%dT%H%M%S", time.gmtime())
    identifier, number = stamp, 1
    while (_migrations(config) / identifier).exists():
        number += 1
        identifier = f"{stamp}-{number}"
    directory = _migrations(config) / identifier
    backups = directory / "backup"
    backups.mkdir(parents=True)
    os.chmod(directory, 0o700)
    manifest: dict = {
        "schema": 1,
        "id": identifier,
        "version": __version__,
        "policy": policy,
        "status": "in-progress",
        "created": [],
        "backups": [],
        "startup": [],
    }
    path = directory / MANIFEST
    _write_manifest(path, manifest)
    kept = 0

    def backup(target: Path) -> str:
        nonlocal kept
        kept += 1
        saved = backups / f"{kept}-{target.name}"
        shutil.copy2(target, saved)
        return str(saved)

    try:
        for step in work:
            if step.action == "mkdir":
                step.dest.mkdir(parents=True, exist_ok=True)
                os.chmod(step.dest, step.mode)
                manifest["created"].append({"kind": "dir", "path": str(step.dest)})
            elif step.action == "link":
                step.dest.parent.mkdir(parents=True, exist_ok=True)
                os.symlink(step.target, step.dest)
                manifest["created"].append({"kind": "link", "path": str(step.dest), "target": step.target})
            else:
                if step.action == "replace":
                    manifest["backups"].append({"path": str(step.dest), "backup": backup(step.dest)})
                assert step.source is not None
                _copy_file(step.source, step.dest, step.mode, step.gid)
                manifest["created"].append(
                    {"kind": "file", "path": str(step.dest), "sha256": _digest(step.dest)}
                )
            _write_manifest(path, manifest)
        for entry in rewrites:
            original = entry.path.read_text()
            saved = backup(entry.path)
            updated = startup.rewrite(original, entry.adapter, reverse=False)
            temporary = entry.path.with_name(f".{entry.path.name}{TEMPORARY}")
            temporary.write_text(updated)
            os.chmod(temporary, stat.S_IMODE(entry.path.stat().st_mode))
            temporary.replace(entry.path)
            manifest["startup"].append(
                {"path": str(entry.path), "backup": saved, "sha256": _digest(entry.path)}
            )
            _write_manifest(path, manifest)
        manifest["status"] = "applied"
    except BaseException:
        manifest["status"] = "partial"
        raise
    finally:
        _write_manifest(path, manifest)
    return identifier


def _load(config: Config) -> list[dict]:
    manifests = []
    root = _migrations(config)
    if root.is_dir():
        for directory in sorted(root.iterdir()):
            try:
                manifests.append(json.loads((directory / MANIFEST).read_text()))
            except (OSError, ValueError):
                continue
    return manifests


def history(config: Config) -> list[str]:
    return [f"{m['id']}  {m['status']}" for m in _load(config)] or ["no migrations recorded"]


def rollback(config: Config, identifier: str | None, force: bool) -> list[str]:
    """Undo one migration: remove what it created (unless changed since), put back
    what it replaced and the startup files it rewrote."""
    candidates = [m for m in _load(config) if m["status"] != "rolled-back"]
    if identifier:
        candidates = [m for m in _load(config) if m["id"] == identifier]
        if not candidates:
            raise CosetError(f"no migration {identifier!r}; see `coset migrate --history`")
        if candidates[0]["status"] == "rolled-back":
            return [f"migration {identifier} was already rolled back"]
    if not candidates:
        return ["nothing to roll back"]
    manifest = candidates[-1]
    messages: list[str] = []
    # What could not be undone stays in the manifest, so a later --force (or a
    # person's own cleanup) finishes the job without redoing what is done.
    left: dict[str, list] = {"startup": [], "created": [], "backups": []}

    for entry in reversed(manifest["startup"]):
        target = Path(entry["path"])
        if target.is_file() and _digest(target) != entry["sha256"] and not force:
            messages.append(f"left {target}: changed since the migration (use --force to restore the old block)")
            left["startup"].append(entry)
            continue
        shutil.copy2(entry["backup"], target)
        messages.append(f"restored {target}")
    for entry in reversed(manifest["created"]):
        target = Path(entry["path"])
        if entry["kind"] == "dir":
            try:
                target.rmdir()
            except FileNotFoundError:
                pass
            except OSError:
                messages.append(f"kept {target}: not empty")
                left["created"].append(entry)
        elif entry["kind"] == "link":
            if target.is_symlink() and os.readlink(target) == entry["target"]:
                target.unlink()
        elif target.is_file():
            if _digest(target) != entry["sha256"] and not force:
                messages.append(f"kept {target}: changed since the migration (use --force to remove it)")
                left["created"].append(entry)
            else:
                target.unlink()
    for entry in manifest["backups"]:
        shutil.copy2(entry["backup"], entry["path"])
        messages.append(f"restored {entry['path']}")
    manifest["startup"] = list(reversed(left["startup"]))
    manifest["created"] = list(reversed(left["created"]))
    manifest["backups"] = []
    manifest["status"] = "rollback-incomplete" if manifest["startup"] or manifest["created"] else "rolled-back"
    _write_manifest(_migrations(config) / manifest["id"] / MANIFEST, manifest)
    messages.append(
        f"rolled back migration {manifest['id']}"
        if manifest["status"] == "rolled-back"
        else f"migration {manifest['id']} is only partly rolled back; see above"
    )
    return messages


def run(config: Config, args) -> int:
    """The `coset migrate` command."""
    if args.history:
        print("\n".join(history(config)))
        return 0
    if args.rollback is not None:
        for line in rollback(config, args.rollback or None, args.force):
            print(f"coset: {line}")
        return 0
    plan = collect(config, args.rc, with_startup=not args.no_startup)
    print(f"coset: migrating from the former name `proj` ({legacy.home()}, {legacy.config_dir()})")
    for line in describe(plan, config):
        print(line)
    if not args.apply:
        if plan.conflicts:
            print(
                f"coset: {len(plan.conflicts)} conflict(s); decide with --conflicts skip|replace "
                "(the default, abort, stops at the first apply)"
            )
        print("coset: this was a dry run; nothing changed. Run it again with --apply to migrate"
              if plan.pending or plan.conflicts else "coset: nothing to migrate")
        return 0
    identifier = apply(config, plan, args.conflicts)
    if identifier is None:
        print("coset: nothing to migrate; everything is already in place")
    else:
        print(
            f"coset: migrated (migration {identifier}); undo it with `coset migrate --rollback`. "
            "Open a new shell to use coset; the old tool keeps working in shells that already have it."
        )
    return 0
