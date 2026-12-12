# coset for coding agents: Python environments

For an agent (or a script) working inside a project that has a `coset`
environment. Every name here is invented; replace `orbit` with the environment
name and `/work/orbit` with the project folder. Both recipes below were run for
real in Bash with Lmod and micromamba (only the package download of `python=3.12` was not); Zsh behaves the same.

## What coset does and does not do

| Kind of Python environment | Support |
|---|---|
| conda, mamba or micromamba environment, by name or by prefix path | **Yes.** coset links it (`python.environment`) and activates it with that manager. |
| `venv` / `virtualenv` inside the project folder | **Partly.** coset has no Python-manager support for it, but it can put the venv's `bin` directory on `PATH` and set `VIRTUAL_ENV` (below). |
| Creating an environment, installing packages | **No.** coset never creates or changes a Python environment, and never deletes one. Create it first with the tool of your choice. |

An environment holds **one** Python choice. Use the conda link *or* the venv
recipe for a given coset environment, not both.

## Before anything else

`coset activate` and `coset deactivate` are shell functions. In a non-interactive
shell they may not exist: `type coset` must say "function". If it does not, source the adapter from
coset's installation (`shell/init.bash` or `shell/init.zsh` next to `bin/coset`; it does not
activate anything), and `coset doctor` tells you what else is missing (the `module` function, the manager).
The commands that only read or edit metadata (`coset config`, `coset env show`,
`coset list`) work without it.

## A venv inside the project folder

```sh
cd /work/orbit
coset create orbit                                   # once; registers this folder
python3 -m venv /work/orbit/.venv                   # create it where it will live
coset config --env orbit paths.prepend='["${project.root}/.venv/bin"]'
coset config --env orbit environment.VIRTUAL_ENV='${project.root}/.venv'
coset env show orbit                                 # check the two settings
```

Write `${project.root}` literally, in single quotes: coset expands it, the
shell must not. Each `paths.prepend` entry has to be absolute after expansion
and **inside the project folder**; anything else is refused (`prepended path
escapes project root`). A venv is not relocatable, so create it at its final
place and do not move the project folder.

Enter, check, leave:

```sh
coset activate orbit        # python, pip and friends now come from /work/orbit/.venv/bin
command -v python          # /work/orbit/.venv/bin/python
echo "$VIRTUAL_ENV"        # /work/orbit/.venv
coset status                # "State: consistent"
coset deactivate            # PATH and VIRTUAL_ENV are exactly as before
```

`coset status` shows `Python env: not configured` for this recipe; that is
expected, because coset only knows about conda-family environments.

## A conda-family environment

```sh
micromamba create -p /work/orbit/.env -y python=3.12   # or conda / mamba; any prefix or name
coset python-env list                                   # names of that manager's environments
coset set-python-env --env orbit /work/orbit/.env       # by absolute prefix (must contain conda-meta/)
coset set-python-env --env orbit scratch                # or by name
coset set-python-env --env orbit scratch --manager conda  # when it is not the default manager
```

Then `coset activate orbit` calls the manager's own `activate`, and
`coset deactivate` its `deactivate`. `$CONDA_PREFIX` is the prefix while active.
The manager's shell integration has to be initialised in the shell
(`coset doctor` checks), and `coset python-env list` needs the manager's
executable on `PATH`.

## Things to know

* One environment is active per shell. If `coset activate` says "already
  active", run `coset deactivate` first; do not unset variables by hand.
* `coset deactivate` also undoes the directory change that `coset activate` made.
* Activation runs the environment's startup hooks and aliases as you. Do not
  activate an environment you did not create or were not told to use.
* Metadata lives outside the project folder (`coset env show orbit` prints the path);
  the project folder needs no coset file and should not get one.
* Never edit `project.toml` by hand if `coset config` can do it: it validates and
  restores the previous document on error. Remove a key with
  `coset config --env NAME --unset KEY`.
