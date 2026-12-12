---
name: coset-modules
description: Use when you want to add or remove tools (compilers, toolchains, applications, library bundles) of a coset project environment, see what you can add, or work out why a tool's version or command is not the one you expected.
---

# Add and remove the tools of a project

Verified 2026-12-12 with coset 0.11.0a1 and Lmod 9.4.2, using invented modules (`gcc`, `cmake`, `simtool`, `pdk-demo`, `suite-team`) in a scratch module folder. Which modules exist, and their categories, depend on the modulefiles your site provides (`MODULEPATH`; `coset doctor` checks it): use `coset avail` on your installation.

## What can I add?
```bash
coset avail                 # every module Lmod can load, grouped: Compilers, Toolchains, Applications (a * marks the default version)
coset avail compiler        # one category, or part of a name: coset avail gcc
coset use --list            # what you may add to a project, by category (names without prefixes)
coset catalog               # the same as JSON, for programs (never shows library files or versions)
```
A module is in a category only if its modulefile says `whatis("Category: compiler|toolchain|application|project")`. Modules without it, or that need a Unix group you are not in, are not offered (`coset catalog` shows `allowed: false`).

## How do I add and remove a tool?
```bash
coset use --env demo gcc cmake simtool/20.1   # a bare name follows the module's default version; name/version pins one
coset use --env demo                          # what demo uses now
coset unuse --env demo cmake
```
* `coset use <name>` looks for `<name>`, `pdk-<name>` and `suite-<name>`. If more than one exists, or none, it is an error, never a guess: give the full name. A module of the same Lmod family replaces the old one (`Replaced gcc/12.2 with gcc/13.3`).
* If `demo` is the active project in this shell, `coset use` reloads it for you (`Project 'demo' updated in this shell`). Otherwise it takes effect the next time `demo` is activated.
* Without `--env` the active project is used.
* The low-level form edits the list only: `coset module add application simtool/20.1 --env demo`, `coset module remove application simtool/20.1 --env demo`, `coset module list application --env demo`. It does **not** reload: run `coset reload` yourself to apply it to an active project.

## How do I add a library module?
Library modules are the ones whose names start with a prefix the site configures (`library_prefixes`, default `pdk-`) or are listed in `library_names`. They are added by name like anything else: `coset use --env demo pdk-demo`. coset never opens or lists their files, and its JSON output only counts them. Which ones exist depends on your site: ask the project's creator or your site administrator.

## Why do I get the wrong version or the wrong command?
* The modules of a project load in this order: `project`, `toolchain`, `application`, `compiler`. When two of them provide the same command, the one loaded last is found first on `PATH`: an application's `tool` beats a toolchain's `tool`. Check with `command -v tool` and `coset use --env demo`.
* A bare name follows the default version of the module, which can change when the site updates it. Pin it: `coset use --env demo simtool/20.1`.
* A private environment of the same name hides the shared one for you. `coset info --env demo` says `Scope: private` or `shared`. Rename or remove your private copy (`coset remove demo`), or use the shared name.

## Why did it fail?
| Message | Cause | What to do |
|---|---|---|
| `no module matches 'zzz'. See: coset use --list` | no such name, or no `Category` tag, or not allowed for you | `coset use --list`; ask your site administrator if you expected it |
| `'x' matches several modules (x, pdk-x, suite-x)` | more than one of the three exists | give the full name |
| `no module matches 'project'` | the `project/` namespace is coset's own: you cannot add it | never add it |
| the tool is missing after `coset module add` | the project was already active | `coset reload` |

## What does this skill not cover?
Entering the project: `coset-activate`. Creating or sharing it: `coset-create-share`. The Python environment: `coset-python`.
