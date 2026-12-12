# Installing COSET

COSET is one product with one command, `coset`. The PyPI distribution that
carries it is called `coset-cli`; the executable and the Python package it
installs are both `coset`.

| What | Name |
|---|---|
| Product | COSET |
| PyPI and TestPyPI distribution | `coset-cli` |
| Python package (`import coset`) | `coset` |
| Command and shell function | `coset` |
| Repository | `manuelblancovalentin/coset` |

There is no `coset-cli` command and no `coset_cli` package. The distribution
name appears only in the commands of a package manager.

## Requirements

Linux, Zsh or Bash, [Lmod](https://lmod.readthedocs.io), and Python 3.10 or
newer for the PyPI package (the `install.sh` installation also supports Python
3.9 with `tomli`). micromamba, conda or mamba are optional. `coset doctor`
reports what is missing and how to get it.

## 1. Personal installation (one user)

```sh
pipx install coset-cli          # or: uv tool install coset-cli
coset init                      # adds the marked block to ~/.zshrc or ~/.bashrc
```

While only pre-releases exist on PyPI, `pipx install "coset-cli==0.11.0a1"` pins
the exact version (an `==` pin needs no `--pre`). To read the shell lines before
adding them: `coset shell-init zsh` (or `bash`); `eval "$(coset shell-init zsh)"`
in your startup file does the same at every login, with one Python start per
shell. `coset init` writes the same lines once into a marked block, so a new
shell starts nothing.

```sh
pipx upgrade coset-cli                          # uv tool upgrade coset-cli
pipx uninstall coset-cli                        # uv tool uninstall coset-cli
python -m pip install --upgrade coset-cli       # inside a virtual environment
python -m pip uninstall coset-cli
```

Removing the package does not edit your startup files: run
`coset init --reverse` first to take the block out. Your environments and
configuration (`~/.coset`, `~/.config/coset`) are never removed.

Run `coset upgrade` only for a checkout or an installation made by
`install.sh`; for a package installation it prints the command of the package
manager instead of changing anything.

Shell integration after an upgrade: the block names the adapter inside the
installed package, which `pipx upgrade` replaces in place. Open a new shell
afterwards. If you change the Python minor version of the environment
(`pipx reinstall --python ...`), run `coset init` again so the block names the
new location.

## 2. Every user of a machine

For an administrator, pipx's global mode installs one version for everyone:

```sh
sudo pipx install --global "coset-cli==0.11.0a1"
```

and a startup snippet for all shells, such as `/etc/profile.d/coset.sh`, loads
the integration with `eval "$(coset shell-init bash)"` (or `zsh`). The site
configuration is `/etc/coset/config.toml`; shared registries and groups are set
up as described in the README ("Shared servers"). Shells that are already open
keep what they loaded. These commands are exercised by the release workflow's
rehearsal; they have not been run on a real server yet.

## 3. Managed servers (versioned, locked)

The release workflow publishes a dependency lock per Python version
(`pylock.coset-cli-0-11-0a1-py3NN.toml`, with SHA-256 hashes and a build
attestation) for administrators who install each version in its own environment
and switch the default by an atomic link. `pipx install --global --suffix=-0.11.0a1
--lock LOCK "coset-cli==0.11.0a1"` is the shape; the exact procedure is in the
maintainer documentation of the release. It was rehearsed locally only up to
the lock install and the refusal of a wrong hash.

## 4. Installations that do not use PyPI

- **A checkout** used in place (`/projects/coset`, say): `bin/coset install`
  links the command and `bin/coset init` loads the adapter. `git pull` updates it.
- **`install.sh`**: a prefix such as `/opt/coset` for a shared server, with the
  group registry set up for you; `coset upgrade` updates it. The raw URL is
  `https://raw.githubusercontent.com/manuelblancovalentin/coset/main/install.sh`.
- **From the former name (`proj`)**: see [migration.md](migration.md).

Never install a checkout, an `install.sh` prefix and a PyPI package into the
same shell's `PATH` and expect them to agree: whichever `coset` comes first on
`PATH` is the one `coset init` and `coset shell-init` describe. `coset doctor`
shows the adapter in use.

## From a development or local build

An editable or local-wheel installation made under another distribution name
(for example `pip install -e .` before the distribution was named `coset-cli`)
and `coset-cli` provide the same package and command, so they cannot live in
one Python environment. Remove the old one yourself, then install:

```sh
python -m pip uninstall coset           # the old distribution name, if you had installed it
python -m pip install coset-cli         # or: pip install -e . in a checkout
```

Nothing here deletes anything for you: not packages, not configuration, not
running shells.
