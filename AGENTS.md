# AGENTS.md

## Purpose

COSET (`coset`: **CO**mputational **SET**up; *declarative working contexts for
scientific computing*) brings the tools, directories and settings for a task
into the current shell and, when you leave, restores the shell state it manages.
It is the tool that was called `proj` up to 0.10.1; see `docs/naming.md` and
`docs/migration.md`. It is a project environment manager for Linux and interactive
Zsh or Bash. It is not a Git wrapper and does not implement Python environments. It
coordinates project metadata with Lmod and, when requested by metadata, a
conda-family Python manager (micromamba, conda, or mamba). `docs/roadmap.md` is
**proposed** work only; nothing in it exists until the README documents it.

Lmod is mandatory and remains authoritative for module dependencies,
environment variables, paths, aliases, conflict handling, and the one-active-
project rule. The configured Python manager remains authoritative for Python environment
activation.

## Invariants

- Never hardcode an installation path. Everything is relative to the tool
  root (the directory holding `bin/`, `coset/`, and `shell/`): the checkout, or
  the prefix chosen in `install.sh` (default `/opt/coset`).
- Canonical executable: `<root>/bin/coset`; manual
  `<root>/share/man/man1/coset.1`; TLDR page
  `<root>/share/tldr/pages/common/coset.md`.
- A checkout used in place (for example `/projects/coset`) may expose relative
  links through `coset install [--bin-dir DIR]`: `DIR/coset`,
  `DIR/../share/man/man1/coset.1` and `DIR/../share/tldr/pages/common/coset.md`,
  each a relative link computed from its own folder to the checkout (the short
  `../coset/...` form when the checkout sits beside `DIR`). The adapters prefer
  those links only when they resolve to the same checkout. Only `coset` is ever
  linked or installed: **never create a command named `proj`** (not in `bin/`, a
  link layout, an installer or an adapter's `PATH` change); the geospatial PROJ
  library owns that executable and must never be shadowed.
- coset is also a Python package (`pyproject.toml`, hatchling): `pipx install coset-cli`,
  `uv tool install coset-cli` or `pip`. **One product, separate names**: the PyPI distribution
  is `coset-cli` (the constant `coset.DISTRIBUTION`, `pyproject.toml`'s `[project] name`,
  `NAME` in `tools/release_check.py` and the workflows' URLs, kept equal by
  `tests/test_package.py`); the import package, the source directory, the command, the shell
  function, the configuration and the variables stay `coset`. Never rename the package to
  `coset_cli`, never add a `coset-cli` command, never resolve package resources by the
  distribution name. Installation and upgrade commands name the distribution; nothing else does.
  `coset upgrade` refuses a package installation and prints the package manager's command.
  The repository keeps `shell/`, `templates/`, `skills/` and `share/` at its top level
  for a checkout and `install.sh`; the wheel carries the first two inside the package
  (`coset/_data`, `config.DATA_ROOT`) and the rest as shared data. Code that needs the
  adapters uses `DATA_ROOT`, never `TOOL_ROOT`. The command is `_coset_entry.py`, which
  re-runs Python with `-I` so a project's Python or `PYTHONPATH` cannot replace coset's
  own code. A package install has no `bin/` of its own, so the adapter adds nothing to
  `PATH`/`MANPATH`; `COSET_EXECUTABLE` names the installed command. `coset shell-init
  bash|zsh` prints the lines that load the adapter (`eval "$(coset shell-init zsh)"`,
  one Python start per shell, which the zero-subprocess rule trades away for people who
  choose it); `coset init` writes the same lines into the marked block, so a login
  still starts nothing. The site configuration of a package install is
  `/etc/coset/config.toml`. `coset upgrade` and `install.sh` stay for checkouts and site
  installs until the maintainer retires them.
- Releases follow `/projects/docs/formal-packages/FORMAL-PACKAGE-STANDARD.md`:
  `.github/workflows/release.yml` (rehearse on TestPyPI from `main`, promote the same
  files to PyPI from a `v*` tag), `tools/release_check.py` (stdlib only). Nothing is
  uploaded, tagged or published without the maintainer's explicit approval for that
  release; a version is never reused; no AI attribution in commits, tags or release notes.
- Site configuration lives at `<root>/etc/config.toml` (written by
  `install.sh`, never overwritten on upgrade); user configuration overrides it
  key by key. Unknown keys are rejected.
- Interactive mutation goes through `shell/init.zsh` or `shell/init.bash`,
  which share `shell/core.sh`; an executable cannot mutate its parent shell.
  Keep `core.sh` portable between Bash and Zsh.
  Site-specific presentation (for example a host's banner or table renderer)
  belongs in that host's profile, sourced after the adapter, never in coset;
  `_coset_render_info` is the supported hook for `coset info`.
- `coset init` owns the marked `# >>> coset initialize >>>` block in startup
  files; it is idempotent and `--reverse` removes it. It also owns the block the
  former name wrote (`# >>> proj initialize >>>`, constants in `coset/startup.py`)
  and replaces it; nothing else in a startup file is ever touched.
- The former name, `proj`, appears in the code only where a persisted interface
  has to be found: `coset/legacy.py` (old directories, old variables, the
  installation marker `.proj-install`), `coset/startup.py` (the old block markers),
  `coset/migrate.py`, the adapters' check for an already-loaded old integration
  (`__PROJ_INITIALIZED`), the installer's refusal of an old prefix, and tests.
  **No `PROJ_*` variable is ever read as a setting** (geospatial PROJ uses names
  like `PROJ_LIB` and `PROJ_DATA`); `coset doctor` and `coset migrate` only name
  the ones still set. The replies to requests that other programs made under the old name were
  moved out of the repository (they remain in its history).
- `coset migrate` is a **copy**: it never changes, moves or deletes anything
  under `~/.proj`, `~/.config/proj` or `~/.cache/proj`, so a shell opened before
  the rename can still leave its environment with the old code. It is a dry run
  unless `--apply`, stops on a file that differs on both sides unless
  `--conflicts skip|replace`, records every change and its backups under
  `<coset home>/migrations/<id>/`, undoes exactly that with `--rollback`, and
  finds everything equal on a second run. It rewrites only the startup block, and
  reports (never edits) references to the old name in hooks, aliases and variables.
  Shared registries and site configuration belong to the site and are not touched
  (`install.sh --import-config` copies a site file into a new prefix).
- The new adapters never load into a shell that already has the old integration
  (two integrations in one shell is a bug), and `coset activate` refuses in a shell
  that holds an environment of the old tool (`PROJ_ACTIVE`).
- The installer refuses a prefix that holds an installation of the former name
  (`.proj-install`) and says what to do; it never writes into one.
- Machine-readable output carries `coset_version` and `schema` 2 (the rename of
  `proj_version` raised it from 1).
- Use `/usr/bin/python3` and the standard library only (falling back to
  `tomli` before 3.11; minimum 3.9). The sole exception is the optional
  `coset configmenu` interface (`coset/menu.py`, Textual), which runs only from
  its private virtual environment, `<root>/libexec/menu`, created by
  `coset configmenu --setup`; nothing else may import it. Its editing logic
  lives in the standard-library `coset/menu_state.py`.
- The `project/` module namespace belongs to the modules coset generates from
  environments (`family("project")`). Metadata validation rejects any
  `modules.*` entry in it, and no picker, catalog, or completion may offer
  one. coset never edits `MODULEPATH` beyond its own cache; making module
  directories visible is the site init's job, and `coset doctor` reports when
  it was not done.
- The configuration menu's module pickers list modules by their Category tag
  (plus untagged ones, flagged, and anything already chosen), with a toggle
  for all categories.
- Modules declare their coset category with `whatis("Category: <compiler|
  toolchain|application|project>")`; `coset avail` and `coset info` build the
  catalog from Lmod output and those tags only, and never list the modules
  coset generates in its own cache. Terminal output goes through
  `coset/render.py`: boxed and colored on a terminal, plain columns when piped.
- `coset configmenu` dialogs close on Escape without changes; the main screen
  never quits with unsaved changes without asking, and the question defaults
  to staying. This prevents an active project
  environment from changing coset's runtime. Only `PREFIX/etc/python`
  (recorded by the installer when the system Python cannot read TOML) or
  `COSET_PYTHON` may select another interpreter. The launcher replaces the
  working directory on `sys.path` with the tool root.
- `coset upgrade` reinstalls through the downloaded archive's own `install.sh`
  (same prefix, recorded mode and group, `--no-init`, `--no-system-init`,
  `--no-install-deps`), keeps `PREFIX/.previous`, never touches
  configuration or startup files, refuses git checkouts, and runs before
  configuration loads so a broken configuration cannot block it. The source
  repository and ref live in `PREFIX/etc/source.toml`; `COSET_UPGRADE_BASE`
  replaces the host for tests.
- Machine-readable output (`coset list --json`, `coset catalog`) is read-only,
  carries a `schema` number that grows when a key is removed, renamed or
  changes meaning (an optional key may be added without raising it), and never
  contains library paths, library versions, or user names. Its only paths are
  `project_root` and the optional `python.prefix`, both taken from metadata
  without looking inside (the environment is never run or read). Libraries are recognised by
  module name (`library_prefixes`, `pdk-` by default, and `library_names`) and are left out
  of ordinary lists, only counted or named apart. Nothing about a library
  tree is read to build either document. The format is in
  `docs/machine-readable.md`.
- Activation records the login's loaded modules (`COSET_LOGIN_MODULES`);
  deactivation, a failed activation, and `coset use`/`unuse` reloads load back
  whatever an environment displaced, so a login's own choices survive.
  `behavior.restore_login_modules` (strictly boolean, default true) switches
  this off. The record is a plain shell variable, never exported (not even
  under `set -a`), replaced at each activation, cleared when the environment
  ends, and not kept at all for a login longer than 4096 characters.
- `coset use`/`coset unuse` find a module by exact name, then `pdk-<name>`, then
  `suite-<name>`; several matches or none is an error, never a guess. Category
  comes from the module's `Category` tag and access from its `Group` tag
  (`any` or no tag means everyone); access is checked before anything else
  about a module is revealed. An entry for the same module, or the same Lmod
  family, is replaced so an environment always loads. For the active
  environment the CLI leaves a `_coset_reapply` snippet in
  `COSET_SHELL_CODE_FILE` for the adapter to evaluate: unload the project
  module while the cached file is still the old one, regenerate it
  (`_materialize`), load it again, and clean up like a failed activation if
  that fails. The CLI never touches the parent shell itself.
- The adapters never take over a prompt. They maintain `COSET_PROMPT_SEGMENT`
  (no subprocess per prompt) and, only when the prompt does not mention it
  and `COSET_PROMPT` is not `off`, put it in front of `PS1`/`PROMPT`. A
  framework that renders the badge itself (dots, unless `DOTS_PROMPT=never`)
  takes precedence so the badge never appears twice. `PROMPT_COMMAND` is
  handled in both its string and array forms.
- Never emulate or fall back from Lmod.
- Project configuration is metadata-driven; never hardcode a project name.
- Managed metadata lives at `<registry>/<name>/project.toml` (private default
  `~/.coset/envs`) and points to the project root. `coset create` and
  `coset config` are the normal interface.
- Shared mode adds a group registry (mode `3770`). Shared environments are
  owner-only (`2755`/`644`) unless created `--group-writable`
  (`2775`/`664`). Writes keep the document's mode and group. The creator is
  the environment directory's owner. World-writable metadata is refused, and
  one invalid document must not break discovery for others.
- A shared environment may belong to a group other than the registry's
  (`--group`, one the creator is in) and has one of three levels: owner-only
  (`2755`/`644`), group-writable (`2775`/`664`), or private to its group
  (`2770`/`660`); `coset access` shows or changes the level and only the creator
  may. Discovery counts an environment the person has no permission to read
  (`Discovery.unreadable`; also a project folder it cannot enter, raised as
  `AccessDenied`, with no path printed) and never names it: `coset list` sums them up in one
  line on stderr, `coset list --json` reports the count as `unreadable` (and
  `skipped` stays for invalid documents).
- `[environment]` values are set with Lmod `pushenv`, so deactivation restores
  the person's own value; only `COSET_*` markers use `setenv`.
  `[environment_paths.<VAR>]` (`prepend`, `append`) adds absolute folders to a
  list variable with `prepend_path`/`append_path` guarded by `isDir`, anywhere
  on disk (unlike `paths.prepend`), and Lmod removes only those entries. A
  variable is in one table or the other; `COSET_*` names are refused. Older coset
  versions ignore the table and drop it when they rewrite a document.
- `coset create --from NAME` copies another environment's document (never its
  `[python.stamp]`) and records `[derived]` (`from`, `date`, `digest` of the
  definition without the stamp); it is a snapshot, and `coset info` says when the
  original changed. `python.spec` names a dependency file; `coset python-env stamp`
  records its SHA-256 in `[python.stamp]`; `coset status` reports a changed file as
  drift. coset hashes files only: it never builds, reads or runs a Python
  environment and never reaches the network.
- `coset status --json` is a provenance record (`docs/machine-readable.md`) with
  no paths and no user names. Only with `--checkout PATH` does coset run Git, and
  only `rev-parse` and `status --porcelain` with `--no-optional-locks` and
  `core.fsmonitor=false`; it never fetches, writes, or changes a checkout. This is
  the one place coset touches Git; it stays out of branches otherwise.
- Command completion lets the everyday commands (`activate deactivate list status
  current use unuse create info`) win a shared prefix when the typed prefix
  matches one, in both `coset.bash` and `_coset`, so `coset ac<Tab>` completes
  `activate`. An empty prefix lists everything. Keep both lists identical and
  covered by `tests/run`.
- The prompt marker carries tokens (`docs/prompt-markers.md`): rows of
  `name|emoji|plain|VARIABLE` from the `[prompt]` configuration (built in:
  `python` 🐍 `CONDA_PREFIX`, `wolf` 🐺 `WOLF_ACTIVE_ENV`), passed to the adapter
  at activation and evaluated at every prompt with shell builtins only. An emoji
  is one code point of East Asian Wide width (validated; no variation selector
  or joiner), and the ASCII form is used for a non-UTF-8 locale, `TERM=linux` or
  `dumb`, `COSET_PLAIN_PROMPT`, or `prompt.plain`. Only while coset itself draws
  the marker (not with `COSET_PROMPT=off`, nor a framework drawing the badge) and
  the `python` token exists, activation sets `CONDA_CHANGEPS1=false` and
  `MAMBA_CHANGEPS1=false` (micromamba ignores the first) and records the
  person's values in plain variables, put back by `_coset_prompt_end` from every
  path that ends or rolls back an activation. It exports `COSET_PROMPT_TOKENS`
  (the names; the contract for other tools) and the internal `COSET_PROMPT_TABLE`.
  Outside an environment coset touches nothing of the manager's or the prompt.
  The emoji list in the doc is the one registry: add a row when adding a token.
- A person's own settings for one environment live with their configuration,
  not in a separate place: `~/.config/coset/projects/<name>.toml` (mode 0600, in
  `coset/userconfig.py`), written by `coset config --env NAME --mine KEY=VALUE`
  (and `--mine KEY`, `--mine --unset KEY`; `coset set-python-env --mine` is the
  Python link), using the names the record and `[behavior]` use. `SETTABLE` is
  the one registry of what it may hold (`python.manager`, `python.environment`,
  `behavior.*`); it can run nothing and unknown keys are refused. To make a
  setting personal, add it there. Whatever is in a person's files is an override:
  the layers are the site's `[behavior]`, the person's, then their file for the
  environment; read behavior through `userconfig.behavior(config, name)`, never
  the global `Config` fields. `discovery.scan` applies `[python]` to environments
  outside the private registry, replacing `python_manager`/`python_environment`
  on the `Project` (so activation, the generated module, `info` and `status`
  agree) and recording the shared link in `Project.python_override`; it never
  writes the shared document and is ignored for a private environment. An invalid
  or world-writable file makes that environment unusable for that person
  (reported with the file's path) rather than silently using the shared link;
  deactivation ignores an unreadable file. `status --json` reports
  `python.environment_source` (`shared`, `override`, `own`); `list --json` never
  reads it. The 0.9.0 location `<coset home>/overrides/<name>.toml` is still
  read and is folded in (and removed) at the next write. `coset create` and
  `coset share` still refuse an existing name.
- Precedence is private, shared, then extra roots; a private environment
  shadows a shared one with the same name.
- `coset share`/`coset unshare` move an environment between your private and the
  shared registry: the document is copied byte for byte (metadata unchanged),
  built beside its destination and renamed into place with the document last,
  and the old copy is removed only afterwards. `share` refuses a name the shared
  registry has; `unshare` is for the directory's owner only. Neither moves the
  environment active in this shell, and `unshare` also refuses while a process
  it can read (`/proc/*/environ`) carries `COSET_ACTIVE=<name>`, unless `--force`;
  that is a best-effort signal, since active state is shell-local.
- `project.root` is shown and used for `cd`, `COSET_ROOT` and `${project.root}`
  as written when it is a plain absolute path (it may be a link, `Project.visible_root`);
  checks and `list --json` use the resolved folder (`Project.root`).
- A shell leaves an environment with what it recorded at activation, never with
  the project's current record: the generated module exports
  `COSET_MAMBA_ENV` and `COSET_PYTHON_MANAGER`, and `coset deactivate` (the CLI's
  `_shell deactivate`) passes those to `_coset_deactivate` when `COSET_MODULE` is
  set. A record changed since is not drift: the CLI says what changed
  (to stderr, so an older adapter says it too), `coset status` reports "this
  shell uses the previous Python environment", and `coset reload`/`coset activate`
  switch (`_coset_reload`; an adapter without it is told to do it by hand). Only
  a Python environment that is not the recorded one is refused, naming what
  differs; `--force` leaves anyway and never touches any other Python
  environment. Nothing here edits a document.
- `BEHAVIOR_SETTINGS` (`coset/config.py`) is the one registry of the
  `[behavior]` settings (`change_directory`, `run_startup_hooks`,
  `restore_login_modules`, `activate_directory`): add one there (its type) and
  in `Behavior`, and validation, a person's per-environment setting and its
  messages follow. `activate_directory` is a template (`${project.root}`,
  `${user}`, `${project.name}`, `${project.metadata}`, `${user.home}`) resolved
  in `shell.activation_directory`: the CLI passes the chosen folder to the
  adapter as the directory to enter (so an older adapter works), a bad template
  or missing folder falls back to the root, and `change_directory = false`
  still wins. No project record changes. A default of such a setting in a
  project record would be one more layer below the person's; none exists yet.
- `--env` is the canonical explicit environment selector. Keep `--project` as
  a compatibility alias unless a deliberate breaking migration removes it.
- Shell initialization must never activate an environment. Only an explicit
  `coset activate` mutates activation state.
- Configuration writes are atomic, validated, and restore the previous document
  if validation fails. Unknown generic configuration keys must be rejected.
- Active state is shell-local. Files are never authoritative for activation.
- TOML interpolation is allowlisted and never evaluates shell syntax.
- Hooks run as child processes and cannot mutate the parent shell.
- Task definitions are validated, but `coset run` is not implemented.
- Shell initialization performs no project scans and starts no subprocesses.
- Completion may discover projects and Python environments only when
  the user requests completion, never while sourcing the adapter.
- Module completion follows action, category, then module. Add candidates come
  from the live Lmod namespace; remove candidates come from selected-project
  metadata. Coset categories are organizational and must not be presented as an
  Lmod taxonomy.
- Lifecycle messages use dots logging helpers when present, with a standalone
  Unicode fallback; coset must not require dots to function.
- Install the `mamba` convenience alias from a first-prompt hook, not while
  sourcing. An early alias breaks parsing of micromamba's generated Zsh hook.
  Never define it when a real `mamba` alias, function, or command exists.

## Architecture

- `bin/`: portable launcher.
- `coset/`: Python control plane.
- `shell/`: Zsh adapter and parent-shell lifecycle.
- `shell/core.sh`: portable lifecycle shared by both adapters.
- `shell/completion.zsh` and `shell/completions/_coset`: native, on-demand Zsh
  completion for both early and late `compinit` ordering.
- `shell/completions/coset.bash`: on-demand Bash completion.
- `install.sh`: POSIX installer (private or shared, prefix, registries, shell
  initialization, optional dependency installation).
- `templates/`: generated Lmod modulefile reference.
- `docs/`: architecture, schema, lifecycle, and troubleshooting.
- `skills/`: one folder per task (`SKILL.md`, `smoke.sh`, `golden.jsonl`), installed with the tool (`INSTALLED_ITEMS` in `install.sh` and `coset/upgrade.py` list what is copied; an older source without `skills/` still installs).
- `tests/`: standard-library unit and shell integration tests.

Runtime files live under XDG directories:

- private project registry: `~/.coset/envs` unless configured;
- shared project registry: configured by the site configuration;
- configuration: `<root>/etc/config.toml`, then `~/.config/coset/config.toml`;
- cache/index/modulefiles: `~/.cache/coset`;
- optional diagnostics: `~/.local/state/coset`.

## Safety

Activation is a trust boundary. Aliases and hooks come from project metadata;
activating someone else's shared environment runs their hooks as you, and coset
says so.
`coset remove` deletes only what coset owns (the environment's document, and on
confirmation its directory and generated modulefile); it never deletes a
project root or a Python environment, asks before acting, and requires
`--yes` without a terminal.
Declarative Lmod state reverses cleanly. Arbitrary external hook side effects
cannot be automatically reversed and should have matching shutdown hooks.

Link installation is idempotent and must refuse conflicting destinations.
This applies independently to the command, manual, and TLDR links.

## Development

Run:

```sh
./tests/run
./tests/benchmark
```

The local development host may not have Lmod installed. Tests use a fake module
function for lifecycle coverage; `coset doctor` must still report the real host
accurately.
