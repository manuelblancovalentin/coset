# Contributing to COSET

Thank you for helping. COSET is maintained by one person in research time, so small, focused
changes with tests get reviewed fastest.

## Before you start

- **Questions and ideas:** open a [Discussion](https://github.com/manuelblancovalentin/coset/discussions).
- **Bugs:** open an [issue](https://github.com/manuelblancovalentin/coset/issues/new) with the
  output of `coset doctor`.
- **Security problems:** don't open an issue. Follow [SECURITY.md](SECURITY.md).
- **Larger changes:** open an issue first, so we can agree on the behaviour before you write code.

## Development setup

COSET runs on Linux, with Zsh or Bash, Lmod, and Python 3.10 or newer for the package.

```bash
git clone https://github.com/manuelblancovalentin/coset
cd coset
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
ruff check coset tools tests _coset_entry.py
python -m unittest discover -s tests
./tests/run            # the shell integration, the installer and the migration (needs zsh)
```

The tests use throw-away directories and fake homes and a fake `module` function, so they need
neither Lmod nor a Python manager. **Never point tests or experiments at your real `~/.coset`,
and never signal processes you did not start.**

## What a change needs

- A test that fails without it. Behaviour that changes the metadata format, the `--json` output
  or the shell lifecycle is described in `AGENTS.md` first.
- The names stay apart: the product is COSET, the PyPI distribution is `coset-cli`, and the
  package, command, configuration and variables are `coset` (docs/naming.md).
- Examples use invented names (`atlas`, `demo`), never real projects, hosts, people or paths.
- Commit messages say what changed and why, in the imperative.

## Releases

Maintainer only; see [docs/maintainers/releasing.md](docs/maintainers/releasing.md).
