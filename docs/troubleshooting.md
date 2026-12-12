# Troubleshooting

## Lmod unavailable

Run:

```zsh
coset doctor
```

Both Lmod itself and its `module` shell function are required. Installing a
package without sourcing Lmod's shell initialization is insufficient.

Starting Zsh from a Bash login shell is a common case: Lmod's exported
variables survive, but the `module` function does not. `coset doctor` then
names the script to source, typically `source $LMOD_PKG/init/zsh` in
`~/.zshrc` before the coset block.

## My environments disappeared after the rename

coset was called `proj` up to 0.10.1 and keeps its data elsewhere
(`~/.coset`, not `~/.proj`). `coset doctor` shows a `former name` line when old
data is still there. Copy it with `coset migrate` (a dry run) and
`coset migrate --apply`; it can be rolled back. See
[migration.md](migration.md).

## "the former proj integration is loaded in this shell"

A startup file still loads the adapter of the old installation, and the new
adapter refuses to load beside it. `coset migrate --apply` (or
`coset init --rc FILE`) replaces the old block; system-wide files are an
administrator's change. Then open a new shell.

## Activation says to source the integration

Run `coset init` (it detects Zsh or Bash from `$SHELL`) and open a new shell.
An executable cannot modify its parent shell.

## `coset` runs a different program

Some systems ship an unrelated `/usr/bin/coset` (the COSET cartography tool).
Initialize the shell so coset's `bin/` directory comes first on `PATH`, or
call the installed launcher by its full path.

## No modules listed, or only `project/<name>`

`coset avail`, the configuration menu, and activation see the modules in
`MODULEPATH`. `module use <dir>` changes only the shell it runs in, and Lmod
does not remember it, so every shell needs the directory from the site init
(for example `module use /opt/modulefiles`). `coset doctor` reports *module
path* when `MODULEPATH` has no module directories. coset's own generated
modules live in `project/` and are never offered as dependencies.

## Shared environments

`coset doctor` checks the shared registry. "not a member of group" means an
administrator must run `usermod -aG <group> <user>`, after which you log in
again. "belongs to <user>" means the environment is owner-only; ask its owner,
or create a group-writable environment.

## Python manager integration unavailable

Initialize the manager's shell hook before activating a project that declares
a Python environment: `micromamba shell init`, `conda init zsh` (or `bash`),
or `mamba shell init`. A `mamba` that was never initialized works when `conda`
is. The convenience alias `mamba` does not replace the hook. `coset doctor`
shows the default manager; `coset info` shows the one a project uses.

## State drift

`coset status` reports manual changes to loaded modules or Python environment
state. Restore the expected state before deactivation, or run
`coset deactivate --force` to leave anyway (the Python environment that is
active is left as it is).

"this shell uses the previous Python environment" is not a hand edit: the
project's Python environment was changed after this shell activated it. Run
`coset reload` to use the new one, or `coset deactivate` to leave. Both work from
a shell that was already open, as long as the installed coset is new; a shell
that sourced the adapter before an upgrade has the old `coset reload`-less
adapter, and is told to deactivate and activate by hand.

## A public command link conflicts

`coset install` never overwrites an existing `bin/coset` beside the checkout. Inspect and resolve the
existing path manually, then rerun installation.
