# Changelog

## 0.11.0a1

The first release under the name COSET, and the first on PyPI. COSET is the tool that was called
`proj` up to 0.10.1 (GitHub only); the data model, the metadata format and the way you work
(`coset activate NAME`, `coset status`, `coset deactivate`) are the same. The tags `v0.9.0` to
`v0.10.1` were re-created with identical contents when the repository's history was normalised.

### Changed behaviour

- **The command, the Python package, the variables and the paths are renamed**: `proj` is `coset`,
  `PROJ_*` is `COSET_*`, `~/.proj` is `~/.coset`, `~/.config/proj` is `~/.config/coset`,
  `~/.cache/proj` is `~/.cache/coset`, and the startup block is `# >>> coset initialize >>>`. Variables
  of the old name are ignored. No command named `proj` is ever installed, so the geospatial PROJ
  tools are never shadowed. See [docs/naming.md](docs/naming.md).
- **Machine-readable output is `schema` 2**: `proj_version` is `coset_version` in `coset list --json`,
  `coset catalog` and `coset status --json`.
- **A site's `info` renderer is `_coset_render_info`** (was `_proj_render_info`), and a site profile
  sources the new adapter.
- **The PyPI package needs Python 3.10 or newer** (the `install.sh` installation still supports 3.9 with
  `tomli`). A package installation reads the site configuration from `/etc/coset/config.toml` and
  leaves `PATH` alone.

### Added

- **`coset migrate`** copies the data of the former name: a dry run unless `--apply`, conflict policies,
  backups and a record under `~/.coset/migrations`, `--rollback`, `--history`, nothing to do on a second
  run. The old directories are never modified, so shells opened before the upgrade keep working. Only the
  tool-owned startup block is rewritten; references in hooks and aliases are reported, never edited.
  See [docs/migration.md](docs/migration.md).
- **Distribution on PyPI as `coset-cli`**: `pipx install "coset-cli==0.11.0a1"`, `uv tool install`, or
  `pip`. The executable and the Python package are both `coset`; `coset shell-init bash|zsh` prints the
  lines that load the shell integration, and `coset init` records the installed command. See
  [docs/install.md](docs/install.md).
- `coset doctor` reports data of the former name and an old integration in the shell.
- The installer refuses a prefix that holds an installation of the former name and can import its site
  configuration (`--import-config`); the new adapters do not load beside the old integration, and
  `coset activate` refuses in a shell that holds an environment of the old tool.
- `coset upgrade` on a package installation prints the package manager's command instead of acting.
- Documentation: [docs/naming.md](docs/naming.md), [docs/migration.md](docs/migration.md),
  [docs/roadmap.md](docs/roadmap.md) (proposed work only), `CITATION.cff`, `SECURITY.md`,
  `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and new artwork.

### Known issues

- Two terminals activating the same environment at the same moment can collide on the generated
  module's temporary file (also in 0.10.1). It is the first task after this release, with failing
  tests first ([docs/roadmap.md](docs/roadmap.md)).

## 0.10.1 and earlier

Released as `proj` on GitHub only; not on PyPI.
