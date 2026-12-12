# Architecture

## Layers

The shell adapters own parent-shell mutation. The Python control plane owns
discovery, validation, planning, diagnostics, and generated modulefiles. Lmod
owns modules, variables, paths, aliases, dependency reference counts, and the
project-family conflict. The project's conda-family manager (micromamba,
conda, or mamba) owns Python environment activation.

The adapters also own on-demand completion and lifecycle presentation.
Completion invokes discovery only after the user requests it. Lifecycle output
delegates to the dots logging API when available, with a standalone fallback;
coset does not require dots.

`shell/init.zsh` and `shell/init.bash` hold only shell-specific glue (locating
the tool root, completion registration, the first-prompt hook, the dots panel).
A site profile sourced after the adapter may define `_coset_render_info` to
draw `coset info` its own way; it receives the environment name followed by
label/value pairs. The Zsh adapter's default draws a dots panel, or the plain
table when dots is absent; Bash prints the CLI table unless a site defines one.
Activation, deactivation, rollback, and the `coset` function live in the
portable `shell/core.sh`, sourced by both.

The CLI deliberately runs with `/usr/bin/python3` and only the standard
library (plus `tomli` before Python 3.11), so an activated project cannot
replace its runtime. Where the system interpreter cannot read TOML, the
installer records another `python3` in `PREFIX/etc/python`; `COSET_PYTHON`
overrides both. The launcher puts the tool root in place of the working
directory on `sys.path`, so a local `coset/` directory cannot shadow it.

## Active state

Active state is shell-local and represented by Lmod plus exported variables:

```text
COSET_ACTIVE
COSET_ROOT
COSET_METADATA
COSET_MODULE
COSET_MAMBA_ENV
COSET_PYTHON_MANAGER
COSET_PREVIOUS_PWD
COSET_MAMBA_SHLVL_BEFORE
```

No state file is authoritative. Separate terminals may activate different
projects.

## Discovery and generation

The private registry is `~/.coset/envs/<name>/project.toml` unless configured.
A shared installation adds a group registry; see Sharing. Registry documents
point to project roots, keeping environment policy separate from repositories.
`coset create` and the configuration helpers manage these documents atomically.
Optional additional roots support shared or pre-existing metadata.

Discovery scans one directory level beneath metadata roots only when a CLI
command needs projects. Shell initialization performs no scan or subprocess.

Validated metadata is rendered atomically to:

```text
~/.cache/coset/modulefiles/project/<name>.lua
```

A content digest prevents unnecessary rewrites. Every generated project module
uses `family("project")` and every dependency uses `depends_on()`.

## Configuration menu

`coset configmenu` is the only component with a third-party dependency
(Textual). Its editing model, `coset/menu_state.py`, is standard-library code
that reuses the validated, atomic `update_document` path; the Textual
interface, `coset/menu.py`, is started by `coset/menu_runtime.py` with the
interpreter of a private virtual environment, `<root>/libexec/menu`, created
by `coset configmenu --setup` from a pinned requirement. The core never imports
it, so coset keeps working where the menu is not installed.

## Installation layout

Nothing is tied to a fixed path. The tool root is the directory holding `bin/`,
`coset/`, and `shell/`, and every other location derives from it:

```text
PREFIX/                    default /opt/coset, chosen in install.sh
  bin/coset                 launcher
  coset/ shell/ share/      code, adapters, manual and TLDR page
  etc/config.toml          site configuration (kept across upgrades)
  envs/                    default shared registry (shared mode)
  libexec/menu/            optional configmenu runtime (kept across upgrades)
  .coset-install            installed version marker
```

`coset init` adds a marked block to a startup file that sources the adapter
from the tool root. The adapter puts `PREFIX/bin`, `PREFIX/share/man`, and
`PREFIX/share` on their search paths.

## Sharing

The shared registry is owned by the configured group with mode `3770`: setgid
gives every new environment that group, sticky prevents removing or renaming
another member's environment, and non-members have no access. Each shared
environment directory belongs to its creator: `2755` with a `644` document
(owner-only) or `2775` with a `664` document (`--group-writable`). Metadata
writes are atomic and keep the existing mode and group.

Module caches stay per user, so activation needs only read access to shared
metadata. Discovery skips invalid documents and reports them, so one broken
environment cannot break coset for the whole group.

## Command ownership

On a checkout used in place (for example `/projects/coset`), `coset install
[--bin-dir DIR]` exposes `DIR/coset` as a relative link to the checkout's
`bin/coset`, idempotently, and refuses conflicts. Without `--bin-dir` the links go
in the `bin/` and `share/` beside the checkout (then the short form
`../coset/bin/coset` is used). The adapters use such links only when they resolve
to the same checkout; a site whose links are not beside the checkout names the
directory with `COSET_GLOBAL_BIN` (and `COSET_GLOBAL_MAN`, `COSET_GLOBAL_SHARE`) in
its profile, before it sources the adapter. Otherwise the adapter puts the
checkout's own `bin/`, `share/man` and `share` on the paths. Only `coset` is ever
exposed: no layout, installer or adapter creates a `proj` command.

The canonical manual is `<root>/share/man/man1/coset.1`. Installation exposes it as
`<share>/man/man1/coset.1`, a relative symbolic link, and the Zsh and Bash
adapters prepend `<share>/man` to `MANPATH` exactly once while preserving the
system defaults.

The canonical concise reference is `<root>/share/tldr/pages/common/coset.md`.
Installation exposes it beneath `<share>/tldr/pages/common`, the system-page layout
defined by TLDR clients. The adapter prepends `<share>` to `XDG_DATA_DIRS` exactly
once, preserving the standard XDG data directories. It does not modify or compete
with the user's downloaded TLDR cache.

Future tools own their own canonical `bin/` directories and may expose relative
links through the same site-wide `bin/`.

## Trust

Activation is explicit and is a trust boundary. A shared environment's hooks
and aliases run as whoever activates it, so coset prints a notice when the
owner is someone else, and refuses world-writable metadata. Declarative state is reversible
through Lmod. Hooks are argv arrays executed without a shell, but may still
produce external side effects. Task execution is deferred.
