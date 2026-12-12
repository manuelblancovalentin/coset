# Releasing COSET

Distribution `coset-cli`, import package and command `coset`. Releases follow the maintainer's
formal package standard: nothing is uploaded, tagged or published without the maintainer's explicit
approval for that release, a version is never reused, and no commit, tag or release note carries
AI attribution.

## One-time setup (owner)

- PyPI and TestPyPI Trusted Publishers for `coset-cli`: owner `manuelblancovalentin`, repository
  `coset`, workflow `release.yml`, environment `pypi` (PyPI) and `testpypi` (TestPyPI).
- GitHub environments: `testpypi` (deployment branch `main`), `pypi` (deployment tags `v*`, a required
  reviewer), a tag ruleset for `v*` blocking updates and deletions, and the Zenodo integration switched
  on for the repository before the release that should get a DOI.

## A release, in two runs

1. **Release commit on `main`.** One commit changes every place that names the version:
   `coset/__init__.py` (the only source), the top section of `CHANGELOG.md`, `CITATION.cff`
   (`version`, `date-released`), the man page header, the README status line and PyPI badge,
   the install commands in the README and `docs/install.md`, and `SECURITY.md`.
   `python tools/release_check.py source` refuses any mismatch.
2. **Rehearsal.** Actions > Release > Run workflow, on `main`, with "Upload to TestPyPI" ticked.
   It builds the wheel and sdist once, records their hashes, installs each on Python 3.10 to 3.14,
   rehearses the dependency lock, waits for approval in `testpypi`, uploads, and installs the
   result back from TestPyPI.
3. **Production.** Push the tag `vVERSION` on the rehearsed commit. This run builds nothing: it fetches
   the rehearsed files, checks them against their hashes and against TestPyPI, waits for approval in
   `pypi`, uploads the identical files, checks what PyPI serves, installs from PyPI, makes and attests
   the dependency locks, and creates a **draft** GitHub release.
4. **Publish the draft** (after the Zenodo integration is on). Publishing triggers the Zenodo
   archive and its DOI; neither can be undone. Then, in a new commit on `main`, add the DOIs to
   `CITATION.cff`, `docs/citation.md` and the README.

Retrying a failed run is safe: an index that already has some of the version's files with the same
hashes is resumed, one with all of them is skipped, and any other file under the version refuses
the release.

## Local checks

```bash
uv build --out-dir /tmp/dist . && uvx twine check --strict /tmp/dist/*
python tools/release_check.py artifacts /tmp/dist
python tools/release_check.py smoke /tmp/dist/coset_cli-VERSION-py3-none-any.whl --python /usr/bin/python3
```

## If the distribution is ever renamed to `coset`

A request to PyPI for the name `coset` is open (pypi/support#13535). If it is granted: one final
release under `coset-cli`, then a canonical release under `coset`, with a migration note; never two
live distributions that install the same package. Only `pyproject.toml`, `coset.DISTRIBUTION`,
`NAME` in `tools/release_check.py` and the workflow URLs name the distribution.
