---
name: coset-diagnose
description: Use when a coset command fails or a project environment does not look right: read what a project is and what is active, check that coset, Lmod and the Python manager are set up, and fix the failures people really hit.
---

# Read the state of coset and fix common problems

Verified 2026-12-12 with coset 0.11.0a1 and Lmod 9.4.2 in a scratch HOME. Anything not listed is not verified.

## What is active, and what is this project?
```bash
coset current            # name of the active project; prints nothing and exits 1 when none
coset status             # the active project: root, module, Python env, "State: consistent" or "drift: ..." (exit 2)
coset status --env demo  # any project, "(not active in this shell)"
coset info --env demo    # the record: scope, owner, root, modules, Python link, "Your settings"
coset list               # every environment you can see, with scope and owner
coset env show demo      # the effective environment coset will generate: modules, variables, paths, aliases, hooks
coset env list           # the generated Lmod modules and whether each is current, stale or missing
```
Active state lives in this shell only (`COSET_ACTIVE` and Lmod's loaded modules). Another terminal can have another project.

## Is coset set up correctly?
```bash
coset doctor      # one line per check, ok or FAIL; exits 1 when any FAIL
```
Checks: the shell adapter is loaded, Lmod is found, the `module` function exists, `MODULEPATH` lists module folders, the Python manager is installed, the module cache, the site configuration (which one is in use depends on how coset was installed), the shared registry if configured, project roots, that every record is valid, and what is left of the former name (`proj`). A `FAIL` line says what to do. `coset doctor` run from a non-interactive shell always fails the first checks: source the adapter (`<coset root>/shell/init.bash` or `init.zsh`) after Lmod's own init.

## Why does `coset status` say "drift"?
| Line | Cause | What to do |
|---|---|---|
| `drift: missing modules: gcc/13.3` | a module of the project was unloaded by hand | `coset reload` |
| `project module is not loaded` | the project's Lmod module was unloaded by hand | `coset deactivate`, then `coset activate` |
| `Python environment is X, expected Y` | you activated another environment by hand | restore it, or `coset deactivate --force` |
| `this shell uses the previous Python environment (...): run coset reload` | someone relinked the project after you activated | `coset reload` |
| `Python environment is behind environment.yml` | the dependency file changed after the stamp | rebuild, then `coset python-env stamp` (see `coset-python`) |
`coset deactivate` still works with module drift; only a Python environment changed by hand is refused (and `--force` overrides it).

## My environments are gone, or I still have `proj` data
coset was called `proj` up to 0.10.1. `coset doctor` shows a `former name` line when data of the old tool is still in `~/.proj` or `~/.config/proj`.
```bash
coset migrate             # a dry run: what would be copied; nothing is written
coset migrate --apply     # copy it, replace the old startup block; the old data is left untouched
coset migrate --rollback  # undo it
```
`--conflicts skip|replace` decides a file that differs on both sides. A shell opened before the upgrade keeps the old tool: leave its environment with `proj deactivate` there; coset does not load beside it (open a new shell).

## Why did a coset command fail?
| Message | Cause | What to do |
|---|---|---|
| `activate must run through the shell integration; run coset init ...` (also `deactivate`, `reload`) | you ran `bin/coset` directly | use the `coset` shell function: `coset init`, or source the adapter |
| `Lmod is unavailable; run coset doctor` | `module` is not defined here | source Lmod's init first, then the adapter |
| `unknown project 'x' (searched: ...)` | wrong name, or you may not read it | `coset list`; a shared one you cannot read is not shown |
| `coset: 1 environment you have no permission to read not shown` | a shared environment or its folder is closed to you | not an error; ask its creator |
| `no module matches ...` | see `coset-modules` | `coset use --list` |
| `skipped invalid environment: <file> is world-writable; refusing to load it` | the record's permissions are unsafe (any other invalid record is skipped the same way, with its reason) | on your own record `chmod go-w <file>`; for a shared one ask its creator |

## What does this skill not cover?
Each task has its own skill: `coset-activate`, `coset-modules`, `coset-create-share`, `coset-python`. Changing the installed coset, the site configuration or Lmod's module path is for your site administrator.
