<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/manuelblancovalentin/coset/main/docs/static/img/coset-logo-dark-animated.png">
    <img src="https://raw.githubusercontent.com/manuelblancovalentin/coset/main/docs/static/img/coset-logo-light-animated.png" alt="COSET" width="380" />
  </picture>

  <p><strong>Declarative working contexts for scientific computing.</strong></p>

  <p>
    <a href="https://pypi.org/project/coset-cli/0.11.0a1/"><img src="https://img.shields.io/badge/PyPI-0.11.0a1%20%28alpha%29-blue" alt="PyPI 0.11.0a1 (alpha)"/></a>
    <a href="https://github.com/manuelblancovalentin/coset/actions/workflows/ci.yml"><img src="https://github.com/manuelblancovalentin/coset/actions/workflows/ci.yml/badge.svg" alt="CI"/></a>
    <img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10+"/>
    <a href="https://github.com/manuelblancovalentin/coset/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT"/></a>
    <a href="https://doi.org/10.5281/zenodo.25111744"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.25111744.svg" alt="DOI"/></a>
  </p>

  <p><sub>Status: alpha (0.11.0a1). COSET is the tool formerly called <code>proj</code>.</sub></p>
</div>

---

> COSET brings the tools, directories and settings for a task into your
> current shell. When you leave, it restores the shell state it manages.

<p>
  <code>coset</code> gives every project a named, reversible working context. One command, <code>coset activate &lt;name&gt;</code>, loads the project's toolchains through <a href="https://lmod.readthedocs.io">Lmod</a>, activates its Python environment (micromamba, conda or mamba), sets its variables, paths and aliases, moves you to the project directory, and runs its startup hooks. <code>coset deactivate</code> undoes all of it. Environments can be private or shared with a Unix group, so a whole team on one server activates the same, consistent setup.
</p>

It runs on Linux with Zsh or Bash, needs nothing beyond the system Python
and Lmod, and is installed with a single script, with or without `sudo`.

```console
$ coset activate atlas
 ✅ - Project 'atlas' activated 🚀
$ coset status
Project:      atlas
Root:         /projects/atlas
Metadata:     /home/alice/.coset/envs/atlas/project.toml
Lmod module:  project/atlas
Python env:   atlas (conda)
State:        consistent
$ coset deactivate
 ✅ - Project 'atlas' deactivated ✨
```

![coset env stack](https://raw.githubusercontent.com/manuelblancovalentin/coset/main/docs/static/img/coset_env_stack.jpg)

## What the name means

**CO**mputational **SET**up: the setup a computation needs, coordinated.
Think of a studio set prepared for a scene: you stay in the same terminal
while the equipment and surroundings change. The mathematical word *coset*
gives the name a scientific association; it does not claim that shell
operations form a group. The longer explanation, and the names it was chosen
over, are in [docs/naming.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/naming.md).

The command, the Python package, the repository and the citation all use one
name: `coset`.

## Coming from `proj`

COSET is the tool that was called `proj` up to version 0.10.1, with the same
data model and the same interaction (`coset activate NAME`, `coset status`,
`coset deactivate`). The rename is compatible: your environments are copied
by one command, it is a dry run until you say `--apply`, it keeps a backup, and
it can be rolled back. Shells opened before the upgrade keep working.

```sh
coset migrate                  # what would change (nothing is written)
coset migrate --apply          # copy ~/.proj and ~/.config/proj, replace the startup block
coset migrate --rollback       # undo it
```

See [docs/migration.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/migration.md). COSET never installs a command
named `proj`, so it cannot shadow the geospatial PROJ tools.

## Where it is going

[docs/roadmap.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/roadmap.md) describes the work planned beyond what this
README documents: switching between contexts in one shell, Git-aware contexts,
profiles, running a command in a context without an interactive shell, and
reproducibility records. Everything in that file is **proposed**; nothing in it
exists yet unless this README says so.

## Citation

If you found this work useful, please consider citing it:

```bibtex
@software{coset2026,
  author = {Blanco Valentin, Manuel},
  title = {{COSET}: Declarative Management of Computational Contexts for Scientific Computing},
  year = {2026},
  publisher = {Zenodo},
  doi = {10.5281/zenodo.25111744},
  url = {https://github.com/manuelblancovalentin/coset}
}
```

The DOI above stands for all versions; each release has its own, listed in
[docs/citation.md](docs/citation.md). Cite the version you used.


## Table of contents

- [What the name means](#what-the-name-means)
- [Coming from `proj`](#coming-from-proj)
- [Where it is going](#where-it-is-going)
- [Why coset](#why-coset)
- [Concepts: what a coset environment is](#concepts-what-a-coset-environment-is)
- [Installation](#installation)
  - [Requirements](#requirements)
  - [Installing from PyPI](#installing-from-pypi)
  - [Running the installer](#running-the-installer)
  - [Installer options](#installer-options)
  - [Upgrading and uninstalling](#upgrading-and-uninstalling)
  - [Using a checkout in place](#using-a-checkout-in-place)
- [Quick start](#quick-start)
- [Creating and managing environments](#creating-and-managing-environments)
  - [Create, list, and inspect](#create-list-and-inspect)
  - [Activate and deactivate](#activate-and-deactivate)
  - [Python environments](#python-environments)
  - [Variables, paths, and aliases](#variables-paths-and-aliases)
  - [Hooks](#hooks)
  - [Working on software in a shared project](#working-on-software-in-a-shared-project)
  - [The configuration menu](#the-configuration-menu)
  - [Removing and renaming](#removing-and-renaming)
- [Toolchains and components (Lmod modules)](#toolchains-and-components-lmod-modules)
  - [Adding modules to an environment](#adding-modules-to-an-environment)
  - [Using a module in one word](#using-a-module-in-one-word)
  - [Making software available as a module](#making-software-available-as-a-module)
- [Shared servers](#shared-servers)
  - [Administrator setup](#administrator-setup)
  - [Per-user setup](#per-user-setup)
  - [Creating shared environments](#creating-shared-environments)
  - [Permissions and trust](#permissions-and-trust)
- [Configuration](#configuration)
  - [Configuration files and keys](#configuration-files-and-keys)
  - [Environment variables](#environment-variables)
- [Project metadata reference](#project-metadata-reference)
- [Command reference](#command-reference)
- [Advanced topics](#advanced-topics)
  - [How activation works](#how-activation-works)
  - [State drift and `coset status`](#state-drift-and-coset-status)
  - [Additional metadata roots](#additional-metadata-roots)
  - [Shell integration, completion, and prompts](#shell-integration-completion-and-prompts)
  - [The prompt segment](#the-prompt-segment)
  - [Customizing `coset info` for a site](#customizing-coset-info-for-a-site)
  - [Choosing the Python interpreter that runs coset](#choosing-the-python-interpreter-that-runs-coset)
- [Troubleshooting](#troubleshooting)
- [Development](#development)

## Why coset

Most research and engineering machines end up with the same problem: each
project needs a particular compiler, a particular CUDA or FPGA toolchain, a
particular Python environment, a few variables, and a working directory, and
people rebuild that state by hand in every terminal. Existing tools each cover
part of it:

| Tool | What it does well | What is missing for this job |
|---|---|---|
| Lmod alone (`module load`, collections) | Loads and unloads software cleanly, with dependency and conflict handling | Knows nothing about Python environments, project directories, hooks, or who owns a setup |
| conda / mamba / micromamba alone | Python and binary packages | Does not manage system toolchains, modules, or per-project shell state |
| direnv | Per-directory variables, loaded automatically on `cd` | Implicit activation on directory change, configuration inside the repository, no clean unload of loaded software, no sharing model |
| Spack environments, Nix, devbox | Reproducible builds of whole software stacks | Heavy to adopt on an existing server; they replace how software is installed rather than coordinating what is already there |
| Shell scripts you `source` | Anything you write | Not reversible, not validated, and every project reinvents them |

`coset` is deliberately the thin layer that coordinates those tools instead of
replacing them:

- **Lmod stays authoritative** for software, variables, paths, aliases, and
  dependency reference counts. Every coset environment becomes a generated Lmod
  module, so deactivation is exactly Lmod's unload.
- **Your Python manager stays authoritative** for Python. coset links an
  existing environment; it never creates or modifies one.
- **Activation is explicit.** Opening a shell or changing directory never
  activates anything; only `coset activate` does.
- **Metadata lives outside the repository**, under `~/.coset/envs` or a shared
  registry, so it works for repositories you cannot or do not want to change.
- **Sharing is built in**, with ownership and Unix-group permissions instead
  of a server or database.
- **It is small and dependency-free**: the system Python standard library, a
  POSIX installer, and shell adapters that start no processes at login.

## Concepts: what a coset environment is

A **coset environment** ("env") is a named TOML document,
`<registry>/<name>/project.toml`, that points at a project directory and
describes the shell state the project needs:

- the **project root** to work in;
- **Lmod modules** grouped into four categories: `compiler`, `toolchain`,
  `application`, and `project`;
- an optional **Python environment** and the **manager** that activates it;
- **environment variables**, **PATH additions**, and **aliases**;
- **startup and shutdown hooks** (commands to run on activation and
  deactivation).

An environment contains no software and no copy of your project. It is a
recipe. When you activate it, coset renders it into an Lmod modulefile,
`~/.cache/coset/modulefiles/project/<name>.lua`, and loads that module. The
module declares `family("project")`, so Lmod guarantees that **one coset
environment is active per shell**. Different terminals can have different
environments active at the same time.

![env activation](https://raw.githubusercontent.com/manuelblancovalentin/coset/main/docs/static/img/env_activation.jpg)


Environments live in **registries**:

- the **private registry**, `~/.coset/envs` by default, visible only to you;
- in a shared installation, the **shared registry**, `/opt/coset/envs` by
  default, visible to every member of a Unix group.

## Installation

### Requirements

- Linux, with Zsh 5.9+ or Bash 4.4+ (both can be used on the same machine).
- [Lmod](https://lmod.readthedocs.io), initialized so that `module` is a shell
  function (`type module`). The installer can install it for you.
- Python 3.11+, or Python 3.9+ with `tomli` (3.10+ for the PyPI package). coset
  prefers `/usr/bin/python3` so a project's Python can never replace coset's own
  runtime; installed with pipx or uv it runs isolated from the active environment.
- Optional: micromamba, conda, or mamba, with its shell integration
  initialized, for projects that use a Python environment.
- Optional: network access once, to install the interactive configuration
  menu (Textual, in a private virtual environment; on Debian and Ubuntu this
  needs the `python3-venv` package).

### Installing from PyPI

COSET is distributed on PyPI as `coset-cli`. The executable and the Python
package are both named `coset`.

```sh
pipx install coset-cli
coset init
```

`uv tool install coset-cli` and `python -m pip install coset-cli` (inside a
virtual environment, for the Python API) work the same way. While only
pre-releases exist, pin the exact version ([PyPI page](https://pypi.org/project/coset-cli/0.11.0a1/)): `pipx install "coset-cli==0.11.0a1"`.
The first PyPI release is not published yet; until then, use the installer
below or a checkout.

`coset init` adds a marked block to your Zsh or Bash startup file that loads the
shell integration (activation has to change your current shell, which no
program started from it can do). To review the lines it would add without
editing anything, run `coset shell-init zsh` (or `bash`). A package installation
leaves your `PATH` alone: the package manager already put `coset` on it.

```sh
pipx upgrade coset-cli          # uv tool upgrade coset-cli
pipx uninstall coset-cli        # uv tool uninstall coset-cli
```

Upgrade and uninstall with the tool that installed it; `coset upgrade` is for
checkouts and installations made by `install.sh`, and says so. A site-wide
configuration for a package installation goes in `/etc/coset/config.toml`.
More in [docs/install.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/install.md).

### Running the installer

From GitHub:

```sh
curl -fsSL https://raw.githubusercontent.com/manuelblancovalentin/coset/main/install.sh | sh
```

Or from a checkout:

```sh
git clone https://github.com/manuelblancovalentin/coset.git
sh coset/install.sh
```

Like the conda installer, it asks one question at a time and shows the
default in brackets; press Enter to accept it, or Ctrl+C at any point to
abort (nothing is left behind). It asks for:

1. **Mode**: `private` (just you) or `shared` (members of a Unix group).
2. **Location**: `/opt/coset` by default, or `~/.local/opt/coset` when you
   cannot write to `/opt`. Any directory works; no `sudo` is needed for a
   private install in your home directory.
3. **Registries**: where private environments live (`~/.coset/envs`) and, in
   shared mode, where shared ones live (`PREFIX/envs`).
4. **Python manager**: the default for new environments (`micromamba`,
   `conda`, or `mamba`); the first one found is suggested.
5. **Shells**: for each installed shell, whether to add coset to its startup
   file. Yes is suggested for the shell you are running, your login shell,
   and any shell that already has a startup file.
6. **Configuration menu**: whether to install the optional interactive
   [`coset configmenu`](#the-configuration-menu), which downloads Textual.

It also checks the requirements and offers to install what is missing: Lmod
through your distribution (`apt-get install lmod`, `dnf install Lmod`; this
needs `sudo`) and, if no Python manager exists, micromamba through its
official per-user installer.

Open a new shell afterwards and run:

```sh
coset --version
coset doctor
```

### Installer options

Every question has a flag, and `--yes` accepts all defaults, for unattended
installs:

| Option | Meaning |
|---|---|
| `--prefix DIR` | Installation directory |
| `--mode private\|shared` | Private install, or shared with a group |
| `--group NAME` | Group for shared mode (default `coset`) |
| `--registry DIR` | Private registry (default `~/.coset/envs`; `~` stays per user) |
| `--shared-registry DIR` | Shared registry (default `PREFIX/envs`) |
| `--python-manager NAME` | Default Python manager: `micromamba`, `conda`, or `mamba` |
| `--shell zsh,bash` | Shells to initialize |
| `--init` / `--no-init` | Add or skip the per-user startup-file block |
| `--system-init` / `--no-system-init` | As root, add or skip the block in the system-wide `zshrc`/`bash.bashrc` |
| `--install-deps` / `--no-install-deps` | Install or skip missing Lmod and micromamba |
| `--with-menu` / `--without-menu` | Install or skip the interactive `coset configmenu` (needs network) |
| `--source DIR`, `--ref REF` | Install from a local tree, or download another branch or tag |
| `--import-config PATH` | Start from the site configuration of an installation of the former name (`proj`): its directory or its `etc/config.toml`; copied as it is, never over an existing one |
| `-y`, `--yes` | Never prompt |

With `curl … | sh`, pass options after `sh -s --`:

```sh
curl -fsSL https://raw.githubusercontent.com/manuelblancovalentin/coset/main/install.sh | sh -s -- --yes --prefix ~/opt/coset
```

### Upgrading and uninstalling

An installed coset upgrades itself:

```sh
coset upgrade                    # check, show what will change, ask, then reinstall
coset upgrade --check            # only report; exits 1 when an update is available
coset upgrade --yes              # no question (required when there is no terminal)
sudo /opt/coset/bin/coset upgrade # when the installation belongs to root (sudo needs the full path)
```

It downloads the archive of the repository and ref this installation recorded
(`PREFIX/etc/source.toml`, written by the installer; `--ref` picks another
branch or tag for one run, and `COSET_REPO`/`COSET_REF` override both), compares
versions, and runs that archive's own `install.sh` against the same prefix with
the choices the installation was made with, so a shared install stays shared.
It keeps `PREFIX/etc/config.toml`, never touches shell startup files, installs
no dependencies, and refreshes the configuration menu only if it is already
installed. Nothing happens when the version is already current (`--force`
reinstalls it, or downgrades). The previous version stays in `PREFIX/.previous`;
to roll back, copy its contents over the prefix. Open a new shell afterwards to
load the updated shell integration and completion.

It does not work on a git checkout used in place (use `git pull`), and the
first upgrade to a release that has this command still needs the installer
(`curl … | sh`). An installation of the former name (`proj`) is never upgraded in
place: install coset in its own directory (`/opt/coset`, with `--import-config`
to carry the site configuration over), run `coset migrate` as each person, and
remove the old directory when no shell opened before the rename remains. See
[docs/migration.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/migration.md). Running the installer again with the same prefix does the
same job and remains available; passing `--python-manager` during an
upgrade changes only that setting.

To uninstall, remove the startup-file blocks, then the prefix:

```sh
coset init --shell zsh --reverse
coset init --shell bash --reverse
rm -rf /opt/coset
```

Private environments in `~/.coset/envs` survive both. In a shared install, the
default shared registry `/opt/coset/envs` is inside the prefix, so move it
first if you want to keep the shared environments.

### Using a checkout in place

A git checkout can be used directly instead of an installation. `coset
install` links the command, manual, and TLDR page into a `bin/` directory and
its sibling `share/` (relative links, so the tree can move as a whole), and
refuses to overwrite anything it did not create. Without options the links go
in the `bin/` and `share/` next to the checkout; `--bin-dir` chooses another
place, which is how a checkout kept with the sources, such as
`/projects/coset`, is exposed from a site-wide tools directory:

```sh
/projects/coset/bin/coset install --bin-dir /tools/bin    # /tools/bin/coset -> ../../projects/coset/bin/coset
/projects/coset/bin/coset init
```

`coset init` then adds the checkout's adapter to your startup file. The only
command installed is `coset`: nothing named `proj` is ever created, so the
geospatial PROJ tools are never shadowed.

## Quick start

```sh
cd ~/projects/atlas
coset create atlas                              # register this directory
coset config --env atlas project.description="Atlas simulation"
coset module add compiler gcc/14 --env atlas    # an Lmod module
coset set-python-env --env atlas atlas          # an existing Python environment
coset activate atlas
```

Configure with `--env` before activating, or activate first and configure the
active environment. Changes to an active environment take effect after
`coset deactivate && coset activate atlas`.

## Creating and managing environments

### Create, list, and inspect

```sh
coset create <name>                 # register the current directory
coset create <name> --root DIR      # register another directory
coset list                          # NAME, SCOPE, OWNER (user:group when shared), DESCRIPTION, ROOT
coset avail [category|name]         # modules Lmod can load, grouped by category
coset info                          # overview: environments and available modules
coset info --env <name>             # every effective setting of one environment
coset env show <name>               # settings plus the generated module path
coset env list                      # generated modules and whether they are current
```

Names may contain letters, digits, dots, underscores, and dashes, and must
not already be in use. `coset create` writes a valid starter document and
prints its path: only the name, root, and Python manager are active, and every
optional field is present as a commented-out example. Edit it with `coset
config` (validated and atomic) or by hand.

`coset config` reads or writes one key at a time, for the active environment
unless `--env` is given:

```sh
coset config project.description="Atlas simulation"   # write
coset config project.description                      # read
coset config --env atlas python.environment            # another environment
coset config --unset environment.ATLAS_MODE           # remove a key
```

`--unset` removes any key `coset config` can set, with the same validation and
rollback; it says so when the key is not set. `project.name` and `project.root`
are required and stay (change the root with `coset config project.root PATH`).
`environment_paths.<VARIABLE>` removes both of that variable's lists. For an
active environment, reactivate to apply the change.

Values use TOML syntax when needed (arrays, quoted strings); plain text is a
string. Unknown keys are rejected, and a change that would make the document
invalid is rolled back. See the
[metadata reference](#project-metadata-reference) for every key.

### Activate and deactivate

```sh
coset activate atlas
coset current            # prints the active name; exits 1 when none is active
coset status             # active environment and whether its state drifted
coset deactivate
```

Activation, in order: validate the metadata, generate or reuse the modulefile,
load it with Lmod (which loads every module dependency), activate the Python
environment, change to the project root, and run startup hooks. If any step
fails, everything already done is undone. Deactivation runs shutdown hooks,
deactivates exactly the Python environment level coset created, unloads the
module, and returns you to the previous directory.

Deactivation leaves with what *this shell* activated, not with what the project
records now. When someone changes the project's Python environment while you
have it active (for example `coset set-python-env --env atlas ...` from another
terminal or a website), `coset deactivate` still works and says so:

```text
coset: the Python environment of 'atlas' was changed after this shell activated it
(it was atlas-3.11, it is now atlas-3.12); deactivating what this shell recorded;
run `coset activate atlas` to use the new one
```

`coset reload` (or `coset activate atlas` in that shell) leaves and enters the
project again, keeping your current directory, to use the new environment.
`coset status` reports such a shell as "uses the previous Python environment".
A Python environment you switched by hand (`conda activate other`) while the
project was active is still refused, naming what differs; `coset deactivate
--force` leaves anyway and keeps hands off the Python environment that is active.

Only one environment is active per shell; deactivate before activating
another. If your login already loaded modules the environment replaces (another
version of the same tool, say), the environment's choice wins while it is
active, and deactivating puts your own modules back (`restore_login_modules = false`
in the `[behavior]` table of the configuration turns this off).

Other programs can read environments and the module catalogue as JSON; see
[machine-readable output](https://github.com/manuelblancovalentin/coset/blob/main/docs/machine-readable.md).

A coding agent working in a project can read
[how coset declares and enters a Python environment](https://github.com/manuelblancovalentin/coset/blob/main/docs/for-project-agents.md)
(conda-family environments and a `venv` inside the project folder).

### Python environments

coset links an **existing** environment; create it with your manager first:

```sh
conda create -n atlas python=3.12          # or micromamba / mamba create
coset python-env list                       # environments of the default manager
coset set-python-env --env atlas atlas
coset set-python-env --env atlas atlas --manager mamba
coset set-python-env --env atlas /path/to/prefix   # by absolute prefix
```

Each environment records its manager in `python.manager`: `micromamba`,
`conda`, or `mamba`. New environments use the configured default
(`python_manager`, set by the installer). Activation calls that manager's shell
function, so its shell integration must be initialized (`micromamba shell
init`, `conda init zsh`, `mamba shell init`). A `mamba` that was never
initialized falls back to `conda`, which manages the same environments. The
manager's root environment appears as `base`.

**Your own Python environment in a shared environment.** When an environment is
not yours, you can use your own conda environment with it while everything
else (modules, variables, paths) stays as it is for everybody:

```sh
coset set-python-env --env atlas --mine my-atlas        # a name, or an absolute prefix
coset set-python-env --env atlas --mine my-atlas --manager conda
coset info --env atlas                                  # "Python override: yours; the shared environment links ..."
coset set-python-env --env atlas --mine --unset         # back to the shared one
```

This is one of your own settings for the environment, kept with your
configuration in `~/.config/coset/projects/atlas.toml` (see
[Your own settings for one environment](#your-own-settings-for-one-environment));
`coset config --env atlas --mine python.environment=my-atlas` is the same thing.
The shared document is never written, nobody else sees the choice, and nothing runs
beyond what the environment already runs. `coset info`, `coset status` and
`coset status --json` (`python.environment_source`: `override`, `shared` or
`own`) say that it is in effect. Reactivate the environment to apply a change.
`--unset` forgets only your choice, never a conda environment. For an environment
of your own, link the Python environment normally (no `--mine`).

### Variables, paths, and aliases

```sh
coset config environment.ATLAS_MODE=development
coset config environment.ATLAS_DATA='${project.root}/data'
coset config paths.prepend='["${project.root}/bin", "${project.root}/scripts"]'
coset config aliases.atlas-root='cd ${project.root}'
```

Values may use four placeholders and nothing else: `${project.name}`,
`${project.root}`, `${project.metadata}`, and `${user.home}`. Shell syntax,
command substitution, and other variables are rejected. PATH additions must
be absolute and stay inside the project root. Lmod applies and reverses all of
these: a variable you set in `[environment]` is saved and put back when the
environment ends (Lmod `pushenv`), not just erased.

To add to a variable that holds a list of folders (`PYTHONPATH`, `PATH`,
`LD_LIBRARY_PATH`), use `environment_paths`. Its entries may lie outside the
project root, are added only when the folder exists, and only those entries are
removed when the environment ends; your own value is left alone:

```sh
coset config 'environment_paths.PYTHONPATH.prepend=["${user.home}/atlas/repo/src"]'
coset config 'environment_paths.PATH.append=["${user.home}/atlas/bin"]'
```

The first entry of `prepend` ends up first. A variable cannot be in both
`[environment]` and `[environment_paths]`, and `COSET_*` names are coset's own.
Everything under `environment_paths` is shown by `coset info`. Older coset
versions ignore this table and drop it the next time they rewrite the document,
so upgrade everyone who shares an environment before using it.

### Hooks

Hooks are commands run on activation (`startup`) and deactivation
(`shutdown`), in the project root, without a shell. Each hook is an argument
array:

```sh
coset config hooks.startup='[["./scripts/check-licenses"], ["make", "-s", "env-check"]]'
coset config hooks.shutdown='[["./scripts/stop-services"]]'
```

A failing startup hook aborts activation and rolls it back. Hooks run as
child processes, so they cannot change your shell; anything they start
outside the shell (servers, mounts) needs a matching shutdown hook.

### Working on software in a shared project

When a team develops a package that the shared environment also installs, coset
stays out of Git and gives each person a way to put their own clone first. The
full recipe, with the reasons, is in
[docs/shared-software-projects.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/shared-software-projects.md). In short:

```sh
# Put your clone ahead of the installed package, for you only, undone on deactivate:
coset config --env atlas 'environment_paths.PYTHONPATH.prepend=["${user.home}/atlas/repo/src"]'

# A branch that changes dependencies: copy the environment and give it its own Python:
coset create atlas-topic --from atlas --python atlas-topic

# Say which file the Python environment is built from, and stamp it after each rebuild:
coset config --env atlas python.spec=/projects/atlas/environment.yml
coset python-env stamp --env atlas
coset status --env atlas                       # exit 2 when the file changed since
coset status --json --checkout ~/atlas/repo    # a record of environment and commit
```

### The configuration menu

`coset configmenu` edits an environment in a full-screen menu instead of one
`coset config` command at a time. Run it inside an active environment, or pass
`--env <name>`:

```text
┌ Configure ─────────────────────────────┐┌ project.toml • unsaved changes ──┐
│ Name         atlas                     ││  4 [project]                     │
│ Scope        private                   ││  5 name = "atlas"                │
│ Owner        alice                     ││  6 root = "/projects/atlas"      │
│ Metadata     ~/.coset/envs/atlas/…      ││❯ 7 description = "Atlas sim"     │
│ ────────────────────────────────────── ││  …                               │
│ Description          Atlas sim         ││❯18 toolchain = ["cmake/3.30"]    │
│ Python environment   not set (recom…)  ││                                  │
│ Toolchain modules    cmake/3.30        ││                                  │
│ …                                      ││                          ✔ valid │
└────────────────────────────────────────┘└──────────────────────────────────┘
```

- **Left panel**: the fixed facts about the environment (name, scope, owner,
  metadata file), then everything you can set: description, project root,
  Python manager, Python environment, environment variables (add, change or
  remove `NAME=value` pairs), startup and shutdown hooks, and modules for each
  category. Unset settings worth filling in are marked
  *recommended*. Click an entry or press Enter to open its dialog.
- **Right panel**: `project.toml` exactly as it will be saved, with changed
  lines marked `❯` and a live validity check.
- **Dialogs** show live choices: Python managers found on `PATH`, the
  manager's environments, and the modules Lmod can load. These lists are
  scanned when a dialog first opens and cached; **Rescan** refreshes them. The
  module dialog lists the modules tagged with that category (see
  [Adding modules](#adding-modules-to-an-environment)) plus untagged ones,
  which are flagged; *Show all categories* reveals the rest, and modules you
  already chose stay visible. It filters as you type; Enter selects the only
  match, or adds a module Lmod does not list, and Space toggles entries.
  coset's own generated `project/<name>` modules are never offered.
- **Saving**: `Ctrl+S` or the *Save changes* entry, through the same
  validated, atomic write as `coset config`. Changes to an active environment
  apply after reactivation.
- **Escape** always closes a dialog without changing anything. On the main
  screen it quits, but with unsaved changes it asks first, and both Escape
  and Enter in that question mean *no, stay*.

The menu is built with [Textual](https://textual.textualize.io) and is the
only part of coset with a third-party dependency. It runs from a private
virtual environment inside the installation, `PREFIX/libexec/menu`, so no
project environment can affect it and the rest of coset never loads it. The
installer offers to set it up (it needs network access); otherwise:

```sh
coset configmenu --setup              # or: sudo /opt/coset/bin/coset configmenu --setup
```

### Removing and renaming

```sh
coset remove atlas                   # asks before removing anything
coset remove atlas --yes             # no questions; keeps other files
coset remove atlas --yes --delete-files
```

`coset remove` shows what it will do and asks `Remove environment 'atlas'?`
(default no). Removing an environment deletes its `project.toml`, which is
what registers it. If anything else exists for it, other files you added to
its directory (`~/.coset/envs/atlas/`, or its folder in the shared registry)
and the modulefile coset generated in `~/.cache/coset`, it lists them and asks
whether to delete those too. `--delete-files` and `--keep-files` answer that
question in advance; with `--yes` alone, they are kept.

It never touches the project directory or the Python environment, which coset
did not create. It refuses to remove the environment active in your shell
(deactivate first), and only the owner can remove a shared environment. If
someone else has the environment active when it is removed, their
`coset deactivate` still works. Without a terminal, `coset remove` requires
`--yes`.

A name cannot be changed after creation: create a new environment with the
same settings and remove the old one.

## Toolchains and components (Lmod modules)

### Adding modules to an environment

Toolchains, compilers, and applications reach an environment as Lmod modules.
Each module goes into one of four categories, which only organize the
metadata; they are not an Lmod concept:

| Category | Typical contents |
|---|---|
| `compiler` | `gcc/14`, `llvm/18`, `nvhpc/24.5` |
| `toolchain` | `cmake/3.30`, `ninja/1.12`, `node/24.18.1`, `cuda/12.6` |
| `application` | `vivado/2024.2`, `matlab/R2024b` |
| `project` | modules shared by a group of related projects |

`coset avail` shows what Lmod can load right now, grouped by these categories,
with each module's versions (`*` marks the default) and the environments that
already use it. `coset avail compiler` or `coset avail gcc` filters the list, and
`coset avail --json` is meant for scripts. `coset info` with no environment
selected shows the same catalog beneath your list of environments, which is
the quickest way to see what to pick when creating a new one.

A modulefile places itself in a category with a tag; modules without one are
listed as *Uncategorized*:

```lua
whatis("Category: toolchain")   -- compiler, toolchain, application, or project
```

```sh
coset avail                                     # what Lmod can load, by category
coset module add toolchain cmake/3.30           # active environment
coset module add compiler gcc/14 --env atlas
coset module list toolchain
coset module remove toolchain cmake/3.30
```

Completion helps: `coset module add toolchain <Tab>` lists the modules Lmod
can load right now, and `coset module remove toolchain <Tab>` lists those the
environment uses. Names in the `project/` namespace are reserved for the
modules coset generates from environments, so an environment cannot depend on
itself or on another environment. coset does not check that a module exists when you add it;
a missing module makes `coset activate` fail and roll back.

### Using a module in one word

`coset use` is the short form of `coset module add`: name the library, suite, or
tool, and coset finds the module, reads its category and who may use it from the
module itself, and records it in the environment.

```sh
coset create atlas --use alpha --use flowkit    # at creation
coset use alpha                                 # in the active environment
coset use beta/1.1 --env atlas          # a pinned version, another environment
coset use                                      # what this environment uses now
coset use --list                               # what you could use, by category
coset unuse alpha
```

- **Names.** `alpha` finds the module `pdk-alpha`, `flowkit` finds
  `suite-flowkit`, and an exact module name (`simtool`, `simtool/20.1`) works too.
  If more than one of those exists, or none does, coset prints the candidates
  and stops; it never guesses. Type the full module name to choose one.
- **Category.** It comes from the module's `whatis("Category: ...")` tag, so you
  never name it. A module without a valid tag is refused with the fix.
- **Versions.** `name/version` pins that version. A bare name stores the bare
  module name, so the module's own default decides (for example a `default`
  symlink to the current release).
- **Effect.** In the active environment the change is applied to your shell as
  well as saved, the way activation would have, and remembered for next time;
  `unuse` unloads it and forgets it. In another environment (`--env`) it takes
  effect at the next activation. A module that cannot coexist with one the
  environment already uses (another version of it, or another member of the
  same Lmod family, such as one `pdk-*` library for another) replaces it, and
  coset says so.
- **Access.** A module may carry `whatis("Group: <unix group>")` (several groups
  separated by commas or spaces, or `any`; no tag means everyone). If you are
  not in one of them, `coset use alpha` stops with *alpha needs the Unix group
  alpha (you are not in it). Ask an administrator.* and `coset use --list` shows
  only what you can use, plus a short section of modules that exist but need a
  group you lack.
- **Completion.** `coset use <Tab>` offers the short names you can use,
  and `coset unuse <Tab>` those the environment uses.

Modules meant for this should be named `pdk-<name>` (libraries) or
`suite-<name>` (tool suites), and carry the tags:

```lua
whatis("Category: project")    -- compiler, toolchain, application, or project
whatis("Group: alpha")          -- who may use it; "any", or omit, for everyone
family("pdk")                  -- libraries of one family replace each other
```

`coset module add/remove` still works unchanged, with an explicit category.

### Making software available as a module

If a tool is not in `module avail`, install it anywhere and describe it with a
small Lua modulefile. A common layout keeps software and modulefiles apart:

```text
/opt/software/node/24.18.1/        the installed software
/opt/modulefiles/node/24.18.1.lua  its modulefile
```

```lua
-- /opt/modulefiles/node/24.18.1.lua
help("Node.js 24.18.1")
whatis("Name: Node.js")
whatis("Version: 24.18.1")
family("node")                       -- at most one node version at a time
whatis("Category: toolchain")        -- where `coset avail` lists it

local root = "/opt/software/node/24.18.1"
prepend_path("PATH", pathJoin(root, "bin"))
setenv("NODE_HOME", root)
```

Then add the directory to Lmod's search path. `module use` affects only the
shell it runs in, so for everyone it belongs in your distribution's Lmod
configuration or the site shell init, and for yourself in your startup file
before the coset block:

```sh
module use /opt/modulefiles             # shared modules
module use ~/modulefiles                # personal modules
```

Check it with `coset avail node`, then run `coset module add toolchain
node/24.18.1`. Lmod's documentation covers modulefiles in depth, including
`depends_on`, `prereq`, and hierarchical module trees.

## Shared servers

A shared installation lets a group of people on one machine use the same
environments: an administrator installs coset once, every group member can
activate every shared environment, and each environment can be changed only
by its creator unless it is made group-writable.

![multi user](https://raw.githubusercontent.com/manuelblancovalentin/coset/main/docs/static/img/multi_user.jpg)

### Administrator setup

1. Create the group and add its members (members must log in again for the
   membership to apply):

   ```sh
   sudo groupadd coset
   sudo usermod -aG coset alice
   ```

   Reusing an existing group, such as the one that already shares a conda
   installation, works too: pass `--group <name>`.

2. Install as root in shared mode:

   ```sh
   curl -fsSL https://raw.githubusercontent.com/manuelblancovalentin/coset/main/install.sh \
     | sudo sh -s -- --mode shared --group coset --python-manager conda
   ```

   `sudo` hides your `PATH`, so name an existing conda or mamba with
   `--python-manager`. The installer offers to create a missing group.

3. Decide how shells load coset:
   - **System-wide**: accept the installer's offer (or pass `--system-init`)
     to add coset to `/etc/zsh/zshrc` (or `/etc/zshrc`) and `/etc/bash.bashrc`
     (or `/etc/bashrc`) for every user.
   - **Site profile**: pass `--no-system-init` and source
     `/opt/coset/shell/init.bash` or `init.zsh` from your own site profile
     scripts (see [Customizing `coset info` for a site](#customizing-coset-info-for-a-site)).
   - **Per user**: pass `--no-system-init` and let each user run `coset init`.

4. Put your module directories on every user's `MODULEPATH`. `module use <dir>`
   changes only the shell it runs in (Lmod does not remember it), so a
   directory such as `/opt/modulefiles` has to be added by the site init that
   already initializes Lmod, for every shell:

   ```sh
   module use /opt/modulefiles      # guarded and idempotent in your site profile
   ```

   An environment's modules can only load if the shell can already see them;
   coset adds nothing but its own generated modules. `coset doctor` reports
   *module path* when `MODULEPATH` has no module directories, and `coset avail`
   and the configuration menu explain the same thing when they find none.

The result:

| Path | Owner and mode | Meaning |
|---|---|---|
| `/opt/coset` | root, readable by all | The code; upgrades need `sudo` |
| `/opt/coset/etc/config.toml` | root, `644` | Site configuration |
| `/opt/coset/envs` | root:`coset`, `3770` | Shared registry: members create entries and nobody else can look inside; setgid keeps the group, sticky stops members from removing each other's environments |

To make coset itself usable only by the group, also run
`sudo chgrp coset /opt/coset && sudo chmod 750 /opt/coset`.

### Per-user setup

Each member, once:

```sh
/opt/coset/bin/coset init --shell zsh      # and/or --shell bash; skip if loaded system-wide
coset doctor                              # expect "shared registry ... ok"
```

`coset doctor` reports a missing group membership and explains how to fix it.
Each user keeps a private registry too; a private environment with the same
name as a shared one takes precedence for that user.

### Creating shared environments

```sh
cd /data/projects/atlas
coset create atlas --shared                     # only you can change it
coset create atlas --shared --group-writable    # any member can change it
coset create atlas --shared --group lab         # the environment belongs to group lab
coset create atlas --shared --group lab --private   # and only lab can see or change it
coset set-python-env --env atlas atlas          # recorded by prefix path
coset module add toolchain cuda/12.6 --env atlas
coset list                                      # SCOPE "shared", OWNER you
```

### Sharing an environment you already have

```sh
coset share atlas                     # move your private atlas to the shared registry
coset share atlas --group-writable    # ... and let any member change it
coset share atlas --group lab         # ... giving it to the group "lab"
coset share atlas --group lab --private   # ... and only lab can see it
coset unshare atlas                   # back to private (only its creator)
```

The environment keeps its name, its metadata and its other files; it is copied
into place and the old copy is removed last, so a failure leaves it where it
was. `coset share` refuses a name the shared registry already has, and neither
command moves the environment active in the current shell. `coset unshare` also
refuses while a program you can see (started from a shell that had activated
it) still has it active; `--force` skips that check. Other people's shells are
invisible to it unless you are root, so tell the group first.

Everyone in the group can now run `coset activate atlas`. For that to work for
them, the project root and the Python environment must be readable by the
group. In a shared environment, `set-python-env` records the environment's
full prefix (for example `/opt/miniforge3/envs/atlas`), so every member
activates the same one regardless of their own conda settings.

### Permissions and trust

- Owner-only environments are created `2755` with a `644` document;
  `--group-writable` ones `2775` and `664`; `--private` ones `2770` and `660`,
  which only their group can see (and change). Edits keep those permissions.
  `coset access <name>` shows the level and `--owner-only`, `--group-writable` or
  `--private` changes it later (only its creator can; the group stays).
- An environment belongs to the registry's group unless created or shared with
  `--group GROUP`, a group you are in. Its members also need access to the
  registry itself, which is the registry's group: the registry is the outer
  gate, the environment's group the inner one.
- `coset list` shows `user:group` as the owner of a shared environment, since
  it belongs to its group. It leaves out shared environments you have no
  permission to read, and those whose project folder you cannot enter, and says
  how many in one line (never their names or paths); `coset list --json` counts them in
  `unreadable` and prints nothing about them.
- `coset config` on an environment you cannot change fails with
  `environment 'atlas' belongs to alice`.
- **Activation is a trust boundary.** Hooks and aliases from someone else's
  environment run as you. coset prints a notice when you activate an
  environment you do not own, and a group-writable environment lets every
  member change those hooks. World-writable metadata is always refused.
- One broken document in the shared registry is reported by `coset list` and
  `coset doctor` and skipped; it does not break coset for anyone else.
- Generated modulefiles are cached per user, so activation only needs read
  access to the shared metadata.

## Configuration

### Configuration files and keys

Two files accept the same keys; the user file overrides the site file key by
key:

1. `PREFIX/etc/config.toml`: site configuration written by the installer.
2. `~/.config/coset/config.toml`: optional per-user configuration.

```toml
schema = 1
registry = "~/.coset/envs"            # private registry; ~ expands per user
shared_registry = "/opt/coset/envs"   # shared registry (shared installs)
group = "coset"                       # required with shared_registry
python_manager = "conda"             # default manager: micromamba, conda, mamba
library_prefixes = ["pdk-"]          # module-name prefixes of protected libraries
library_names = ["iplibs"]           # protected libraries that do not use a prefix
project_roots = ["/srv/team-envs"]   # extra metadata roots
module_cache = "~/.cache/coset/modulefiles"

[behavior]
change_directory = true              # cd to the project root on activation
run_startup_hooks = true             # run startup hooks on activation
restore_login_modules = true         # deactivate loads back login modules the environment displaced
activate_directory = "${project.root}/${user}"   # where activation leaves the shell (default: the project root)

[prompt]
show_tokens = true                   # emoji in the marker for a Python or wolf environment
hide_manager_prefix = true           # no "(environment)" from the Python manager while coset is active
plain = false                        # always the ASCII form of the tokens
```

#### Your own settings for one environment

Whatever is set in your own files is your override, so there is no separate
mechanism: `~/.config/coset/config.toml` holds your settings for every
environment, and `~/.config/coset/projects/NAME.toml` holds them for one
environment, with **the same names** (it is a configuration file that applies to
that environment only; mode 0600, written by coset and fine to edit by hand):

```toml
schema = 1

[python]                              # your own Python environment for a shared one
manager = "conda"
environment = "my-atlas"

[behavior]                            # the same settings as [behavior] above
activate_directory = "${project.root}/${user}"
```

You do not have to write it. `--mine` sets, reads and forgets a key in it, for
any setting you may change:

```sh
coset config --env atlas --mine behavior.activate_directory='${project.root}/${user}'
coset config --env atlas --mine python.environment=my-atlas   # = coset set-python-env --mine
coset config --env atlas --mine behavior.change_directory     # print your value
coset config --env atlas --mine --unset behavior.activate_directory
coset config --env atlas --mine --unset python                # forget the whole Python link
```

Later wins, key by key: the site's `[behavior]`, your `[behavior]`, your file for
that environment. Nothing in the environment's record changes and nobody else
sees your files. A key you may not change this way (`project.root`, modules,
aliases, hooks, ...) is refused with the list of those you may. `coset info`
shows "Your settings" when you have some.

| Setting | Meaning |
|---|---|
| `behavior.change_directory` | `false` leaves the shell where it is, whatever `activate_directory` says |
| `behavior.run_startup_hooks` | run the startup hooks on activation |
| `behavior.restore_login_modules` | put your login's modules back on deactivation |
| `behavior.activate_directory` | a path template for where activation lands; default the project root |
| `python.environment`, `python.manager` | your own Python link, for an environment that is not yours |

`activate_directory` takes `${project.root}`, `${user}` (your login name),
`${project.name}`, `${project.metadata}` and `${user.home}`, and must expand to an
absolute path. If the folder does not exist or cannot be entered, activation
goes to the project root, silently (a line on stderr with `COSET_VERBOSE=1`); a
template that is relative or uses an unknown variable says so and uses the root.
`${project.root}`, aliases, `paths.prepend` and `COSET_ROOT` are not affected.
It is read when you run `coset activate`, so it needs only the new `coset`, not a
new shell; an environment that is already active needs `coset reload`.
`coset 0.9.0` kept the Python link in `~/.coset/overrides/NAME.toml`; that file is
still read and moves into the new one the next time you change a setting there.

Unknown keys are rejected, so typos fail loudly. `coset doctor` shows the
effective site configuration, registries, and Python manager.

### Environment variables

| Variable | Overrides |
|---|---|
| `COSET_HOME` | Private registry home (`$COSET_HOME/envs`) |
| `COSET_CONFIG`, `COSET_SITE_CONFIG` | User and site configuration files |
| `COSET_SHARED_REGISTRY`, `COSET_GROUP` | Shared registry and its group |
| `COSET_PYTHON_MANAGER` | Default Python manager |
| `COSET_PROJECT_ROOTS` | Extra metadata roots (colon-separated) |
| `COSET_CACHE_HOME` | Cache directory (`~/.cache/coset`) |
| `COSET_PYTHON` | Interpreter that runs coset |
| `COSET_VERBOSE` | Any value but `0`: say when `activate_directory` falls back to the root |
| `COSET_PROMPT` | `off` stops the adapters from adding the prompt segment |
| `COSET_PLAIN_PROMPT` | `1` writes the prompt tokens in ASCII (`py`, `wolf`) instead of emoji |
| `COSET_GLOBAL_BIN`, `COSET_GLOBAL_MAN`, `COSET_GLOBAL_TLDR` | Link targets of `coset install` |

While an environment is active, coset sets `COSET_ACTIVE`, `COSET_ROOT`,
`COSET_METADATA`, `COSET_MODULE`, `COSET_MAMBA_ENV` (the Python
environment) and `COSET_PYTHON_MANAGER` (its manager); they record what this shell
activated, which is what `coset deactivate` undoes even if the project's record
changed since. `COSET_ACTIVE` is the one for other tools to read: it is non-empty
exactly while an environment is active in this shell. When coset draws the prompt
marker it also exports `COSET_PROMPT_TOKENS`, the names of the tokens it shows
(see [Prompt markers](https://github.com/manuelblancovalentin/coset/blob/main/docs/prompt-markers.md)).

## Project metadata reference

```toml
schema = 1

[project]
name = "atlas"                         # required; fixed after creation
root = "/projects/atlas"               # required
description = "Atlas simulation"       # defaults to the name
shell = "zsh"                          # zsh or bash; informational

[python]
manager = "conda"                      # micromamba, conda, or mamba
environment = "atlas"                  # name, or absolute prefix path
spec = "/projects/atlas/environment.yml"   # the file it is built from (optional)

[modules]
compiler = ["gcc/14"]
toolchain = ["cmake/3.30", "ninja/1.12"]
application = []
project = []

[environment]
ATLAS_MODE = "development"
ATLAS_DATA = "${project.root}/data"

[environment_paths.PYTHONPATH]         # added to a list variable, then removed again
prepend = ["${user.home}/atlas/repo/src"]   # only if the folder exists
append = []

[paths]
prepend = ["${project.root}/bin"]      # must stay inside the root

[aliases]
atlas-root = "cd ${project.root}"

[hooks]
startup = [["./scripts/check-licenses"]]
shutdown = [["./scripts/stop-services"]]

[commands.build]                       # validated; execution reserved
description = "Build the project"
command = ["./scripts/build"]
```

Keys accepted by `coset config`: `project.description`, `project.root`,
`project.shell`, `python.manager`, `python.environment`, `python.spec`,
`paths.prepend`, `hooks.startup`, `hooks.shutdown`, `modules.<category>`,
`environment.<VARIABLE>`, `environment_paths.<VARIABLE>.prepend|append`, and
`aliases.<name>`. The `[python.stamp]` and `[derived]` tables are written by
`coset python-env stamp` and `coset create --from`, never by `coset config`. Details:
[docs/metadata.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/metadata.md).

## Command reference

| Command | Purpose |
|---|---|
| `coset create <name> [--root DIR] [--from NAME] [--python ENV] [--shared [--group GROUP] [--group-writable\|--private]] [--use NAME]...` | Register a project |
| `coset share <name> [--group GROUP] [--group-writable\|--private]` / `coset unshare <name> [--force]` | Move a private environment to the shared registry, or back |
| `coset access <name> [--owner-only\|--group-writable\|--private]` | Show or change who can see and change a shared environment |
| `coset use [name[/version]]... [--env NAME] [--list]` | Use a library, suite, or tool; with no name, show what is used |
| `coset unuse <name>... [--env NAME]` | Stop using a module |
| `coset list [--json] [--scope all\|shared\|private] [--under DIR]...` | List environments with scope and owner; `--json` prints a snapshot for other programs |
| `coset catalog` | Print, as JSON, the modules, suites and bundles a person may add to a login |
| `coset avail [category\|name] [--json]` | List the modules Lmod can load, by category |
| `coset activate <name>` / `coset deactivate [--force]` | Enter or leave an environment; `--force` leaves although the Python environment was switched by hand |
| `coset reload` | Leave and enter the active environment again, to pick up a record changed after this shell activated it |
| `coset remove <name> [--yes] [--delete-files\|--keep-files]` | Delete an environment, asking first |
| `coset current` | Print the active environment |
| `coset status [--env NAME] [--json] [--checkout PATH]` | Show the active environment and any drift, including a Python environment older than its dependency file; `--json` prints a provenance record, `--checkout` adds a Git checkout's commit |
| `coset info [--env NAME]` | Show one environment's settings; with none selected, an overview of environments and available modules |
| `coset config [--env NAME] <key>[=<value>]` | Read or write metadata |
| `coset config [--env NAME] --unset <key>` | Remove a key from the metadata |
| `coset configmenu [--env NAME] [--setup]` | Edit an environment in an interactive menu |
| `coset set-python-env [--env NAME] [--manager M] <environment>` | Link a Python environment |
| `coset set-python-env [--env NAME] --mine [--manager M] <environment>` | Use your own Python environment with a shared one, for you only |
| `coset set-python-env [--env NAME] --mine --unset` | Go back to the shared Python environment |
| `coset python-env list [--manager M]` | List Python environments |
| `coset python-env stamp [--env NAME]` | Record the hash of `python.spec`, after the Python environment was rebuilt from it |
| `coset module {list\|add\|remove} <category> [module] [--env NAME]` | Manage Lmod modules |
| `coset env list` / `coset env show <name>` | Inspect generated modules |
| `coset doctor` | Check the installation and this shell |
| `coset init [--shell zsh\|bash] [--rc FILE] [--reverse]` | Add or remove the startup-file block |
| `coset upgrade [--check] [--yes] [--force] [--ref REF]` | Reinstall coset from its source repository |
| `coset install` | Link a checkout into the neighbouring `bin/` and `share/` |
| `coset --version` | Print the version |

`--project` is accepted as an older spelling of `--env`. The complete
reference is `man coset`; `tldr coset` has short examples.

## Advanced topics

### How activation works

`coset` has two parts. The command, `bin/coset`, is a Python program that
validates metadata, renders modulefiles, and prints shell code. The shell
adapter (`shell/init.zsh` or `shell/init.bash`, sharing `shell/core.sh`)
defines a `coset` shell function, because only a function can change the shell
you are typing in. For `activate`, the function asks the command for a line
such as `_coset_activate atlas /projects/atlas project/atlas …` and evaluates
it.

The generated module for the metadata example above contains, in part:

```lua
family("project")
depends_on("cmake/3.30")
depends_on("ninja/1.12")
depends_on("gcc/14")
setenv("COSET_ACTIVE", "atlas")
pushenv("ATLAS_MODE", "development")
prepend_path("PATH", "/projects/atlas/bin")
set_alias("atlas-root", "cd /projects/atlas")
```

A content digest avoids rewriting it when nothing changed. Nothing about
activation is stored outside the shell itself. See
[docs/architecture.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/architecture.md) and
[docs/lifecycle.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/lifecycle.md).

### State drift and `coset status`

If you unload one of the environment's modules or switch Python environments
by hand, `coset status` reports the drift and exits with status 2, and `coset
deactivate` refuses to guess how to undo it, naming what differs. Restore the
expected state (for example `conda activate atlas`) and deactivate again, or
run `coset deactivate --force`. A project whose Python environment was *changed
in its record* after the shell activated it is not drift: see
[Activate and deactivate](#activate-and-deactivate).

![drift](https://raw.githubusercontent.com/manuelblancovalentin/coset/main/docs/static/img/drift.jpg)

### Additional metadata roots

`project_roots` (or `COSET_PROJECT_ROOTS`) adds directories that are searched
one level deep for `*/project.toml`, for example environments kept in a
repository of team configuration. Search order is also precedence: private
registry, shared registry, then extra roots.

### Shell integration, completion, and prompts

The startup-file block that `coset init` writes only sources the adapter.
Sourcing it never activates an environment, scans for projects, or starts a
process, so it adds a couple of milliseconds to shell startup. The adapter:

- puts coset's `bin/`, manual, and TLDR directories on `PATH`, `MANPATH`, and
  `XDG_DATA_DIRS`, once;
- shows `[coset:<name>]` in the prompt while an environment is active (see
  [The prompt segment](#the-prompt-segment));
- registers completion for commands, options, environment names, Python
  environments, and Lmod modules, computed only when you press Tab. The
  everyday commands (`activate deactivate list status current use unuse create
  info`) win a shared prefix, so `coset a<Tab>` and `coset ac<Tab>` complete
  `activate`; `coset acc<Tab>` gives `access` and `coset av<Tab>` gives `avail`,
  and `coset <Tab><Tab>` lists everything;
- adds a `mamba` alias for `micromamba` at the first prompt, unless a real
  `mamba` exists;
- uses the dots shell framework's `ok`/`info`/`error` helpers and panel for
  `coset info` when dots is loaded, with a plain fallback otherwise.

### The prompt segment

While an environment is active, the adapters show `[coset:<name>]` in front of
your prompt, and nothing once it is deactivated:

```text
user@host:~$ coset activate maple
[coset:maple] user@host:maple$
```

Whoever owns the prompt should draw it, so this is a default, not a takeover:

- The adapter maintains `COSET_PROMPT_SEGMENT` (empty when nothing is active)
  in the shell's own format, with no subprocess per prompt.
- If the prompt does not mention that variable, the hook puts the segment in
  front of `PS1` (Bash) or `PROMPT` (Zsh), and again if a theme rebuilds the
  prompt. A prompt that wants it elsewhere includes it itself, for example
  `PS1='\u@\h \w ${COSET_PROMPT_SEGMENT}\$ '`; the hook then leaves `PS1`
  alone. In Zsh the value uses prompt escapes, so place it with `prompt_subst`.
- A framework that already draws the badge from `$COSET_ACTIVE` takes
  precedence: with dots loaded, coset adds nothing (unless `DOTS_PROMPT=never`),
  so the badge never appears twice.
- `COSET_PROMPT=off` disables the automatic insertion (the variable is still
  maintained), and `NO_COLOR` makes the segment plain text.

Any other prompt can read `$COSET_ACTIVE` directly.

The marker also carries a small emoji for each kind of environment that is on in
this shell, read at every prompt, and the Python manager's own `(environment)`
prefix is switched off while coset is active, since the snake says the same:

```text
[coset:maple 🐍 🐺] user@host:maple$
```

| Token | Shown while |
|---|---|
| 🐍 `python` | `CONDA_PREFIX` is set |
| 🐺 `wolf` | `WOLF_ACTIVE_ENV` is set |

Outside an environment nothing changes: coset never edits your conda settings or
prompt when it is not active, and a prefix already in your prompt before
`coset activate` stays. The ASCII form (`[coset:maple py wolf]`) is used when the
locale is not UTF-8, `TERM` is `linux` or `dumb`, or `COSET_PLAIN_PROMPT=1`. The
`[prompt]` table of the configuration adds tokens (one row each), removes
them, or switches the tokens (`show_tokens`) or the prefix change
(`hide_manager_prefix`) off. The list of emoji taken, the variables other tools
read, and the details are in [docs/prompt-markers.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/prompt-markers.md).

### Customizing `coset info` for a site

A site profile sourced after the adapter can draw `coset info` its own way by
defining `_coset_render_info`, which receives the environment name followed by
label/value pairs:

```bash
. /opt/coset/shell/init.bash

_coset_render_info() {
  local name=$1
  shift
  printf '== %s ==\n' "$name"
  while (( $# >= 2 )); do printf '  %s: %s\n' "$1" "$2"; shift 2; done
}
```

The same profile is the place for site-specific banners or links; keep them
there rather than in coset.

### Choosing the Python interpreter that runs coset

coset runs with `/usr/bin/python3` so that an active environment's Python can
never replace it. If the system Python cannot read TOML (before 3.11, without
`tomli`), the installer records a suitable `python3` in `PREFIX/etc/python`.
`COSET_PYTHON` overrides both.

## Troubleshooting

Start with `coset doctor`; every failing check names the fix. Common cases:

- **`activate must run through the shell integration`**: run `coset init` and
  open a new shell.
- **`module function: not initialized in this shell`**: Lmod's shell function
  is missing, often after starting Zsh from a Bash login. Add the `source
  …/lmod/init/zsh` line that doctor prints to your startup file.
- **`<manager> shell integration is unavailable`**: initialize the Python
  manager's shell hook (`conda init zsh`, `micromamba shell init`).
- **`not a member of group 'coset'`**: ask for `usermod -aG coset <user>`, then
  log in again.
- **`coset avail` or the configuration menu lists no modules** (or only
  `project/<name>`): `MODULEPATH` has no module directories in this shell.
  `module use /opt/modulefiles` fixes the current shell only; add it to the
  site init so every shell has it (`coset doctor` shows the *module path*
  check).
- **`coset` runs a different program**: some systems ship an unrelated
  `/usr/bin/coset` (the COSET cartography tool); initialize the shell so coset's
  `bin/` comes first.

More in [docs/troubleshooting.md](https://github.com/manuelblancovalentin/coset/blob/main/docs/troubleshooting.md).

## Development

```sh
./tests/run          # unit tests plus Zsh, Bash, installer, and sharing checks
./tests/benchmark    # shell initialization time
```

The tests use fake `module` and Python-manager functions, so they run on
machines without Lmod or conda; `coset doctor` always reports the real host.
Task definitions (`[commands.*]`) are validated and displayed, but `coset run`
is not implemented yet. Contributor notes and invariants are in
[AGENTS.md](AGENTS.md).
