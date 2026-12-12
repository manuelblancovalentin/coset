# The name

**COSET** — *Declarative working contexts for scientific computing.*

> COSET brings the tools, directories and settings for a task into your
> current shell. When you leave, it restores the shell state it manages.

The distribution, the Python import, the shell command and the repository are
all `coset`. Until version 0.10.1 the tool was called `proj`; see
[migration.md](migration.md) for what changed and how to carry your data over.

## Why COSET

On a shared research machine, moving from one piece of work to another often
means changing compilers, a Python prefix, vendor tools, paths, aliases and the
working directory. The researcher makes one decision: what to work on. COSET
coordinates the setup that follows.

**CO**mputational **SET**up is the primary mnemonic. *Context settings*,
*computational settings* and *coordinated setup* reinforce it. Think of a
studio set prepared for a scene: the researcher stays in the same terminal
while the equipment and the surroundings change.

The mathematical word *coset* gives the name a scientific association. It does
not claim that shell operations form a group, and nothing in the tool depends
on group theory.

## Why it is not called `proj`

The original name was easy to recall, but:

- the name `proj` was already taken on PyPI by an unrelated project;
- the geospatial PROJ library installs an executable called `proj` (a conda
  environment with the `proj` package has one on its `PATH`, for example), so a
  second `proj` command would shadow one of them without a warning.

One short name was wanted for the package, the command, the repository and
publications. COSET never installs a command named `proj`, in any layout
(`install.sh`, `coset install`, the adapters' `PATH` changes): see the tests in
`tests/run` ("coset never installs or shadows a proj command").

## Other things called `coset`

Checked before the name was adopted; none is a conflict for the names above,
but they are worth knowing when searching:

- Google's [`coset`](https://github.com/google/coset) is an unrelated Rust
  library (COSE data structures). It lives in the Rust crates ecosystem, not
  on PyPI.
- *Coset* is a term in group theory.

## Names that carry it

One product, several identifiers, kept apart on purpose:

| Component | Name |
|---|---|
| Product, documentation, releases, citation | COSET |
| Repository | `manuelblancovalentin/coset` |
| PyPI and TestPyPI distribution | `coset-cli` |
| Python package (`import coset`), source directory | `coset` |
| Command, shell function, manual page, completions | `coset` |
| Configuration and variables | `~/.coset`, `~/.config/coset`, `COSET_*` |

The distribution name appears only where a package manager needs it
(`pipx install coset-cli`, `pip show coset-cli`); there is no `coset-cli`
command and no `coset_cli` package. In the source it is one constant,
`coset.DISTRIBUTION`, which `tests/test_package.py` keeps equal to
`pyproject.toml`, the release script and the workflows.

## What you lose, and how it is made up for

`proj<Tab>` was an obvious cue for "project". With a name that does not say
"project", discoverability comes from other places:

- shell completion: `coset a<Tab>` completes `activate`, and the everyday
  commands win a shared prefix;
- a concise `coset --help`;
- the manual page summary and the TLDR page, which contain the words
  *project*, *environment* and *working context*.

## What did not change with the name

The data model is the same. A *project* is still a named environment described
by `project.toml`, the generated Lmod modules still live in the `project/`
namespace (`family("project")`), and shared registries, group permissions and
personal per-environment settings keep their meaning. Only the tool's own
identifiers moved:

| Before | Now |
|---|---|
| `proj` command, `proj` Python package | `coset` |
| `PROJ_*` variables | `COSET_*` |
| `~/.proj/`, `~/.config/proj/`, `~/.cache/proj/` | `~/.coset/`, `~/.config/coset/`, `~/.cache/coset/` |
| `# >>> proj initialize >>>` in startup files | `# >>> coset initialize >>>` |
| `/opt/proj` (default prefix) | `/opt/coset` |
| `proj_version` in JSON output (`schema` 1) | `coset_version` (`schema` 2) |
| `_proj_render_info` (site `info` renderer) | `_coset_render_info` |
