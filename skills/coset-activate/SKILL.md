---
name: coset-activate
description: Use when you want to enter or leave a project environment with coset, control which folder the shell lands in, or change how activation behaves for you only (personal settings with `coset config --mine`).
---

# Activate a project and choose where the shell lands

Verified 2026-12-12 with coset 0.11.0a1 (the `--mine` behavior settings do not exist in 0.9.0 or older: check `coset --version`), in Bash with Lmod 9.4.2. Anything not listed here is not verified.

## How do I enter and leave a project?
```bash
coset activate demo      # loads the project's Lmod module, its Python environment, aliases, hooks; goes to the project root
coset current            # prints the active name; exits 1 and prints nothing when none is active
coset status             # "State: consistent" when nothing was changed by hand
coset deactivate         # undoes it all and returns to the folder you were in
```
* One project per shell. `coset activate other` while `demo` is active is refused: deactivate first.
* `activate` and `deactivate` are shell functions. In a script, `bash -c` or an agent's non-interactive shell they do not exist: source `<coset root>/shell/init.bash` (or `init.zsh`) first.
* `coset reload` leaves and enters the active project again and keeps your folder. Use it after a change you made to the project while it is active (modules, Python link). `coset activate demo` in a shell holding an older record of `demo` does the same.

## Where does the shell land, and how do I change it?
By default in the project root. Your own settings change that for you only; nobody else sees them and the project is not edited:
```bash
coset config --env demo --mine 'behavior.activate_directory=${project.root}/${user}'
coset config --env demo --mine behavior.activate_directory        # print it
coset config --env demo --mine --unset behavior.activate_directory
```
* Keys you may set: `behavior.activate_directory`, `behavior.change_directory` (`false`: never move the shell), `behavior.run_startup_hooks`, `behavior.restore_login_modules` (`true` or `false`), and `python.environment`, `python.manager` (see the Python skill). Anything else (`project.root`, modules, hooks) is refused with this list.
* Put a setting in `[behavior]` of `~/.config/coset/config.toml` to apply it to every project. Order, later wins: the site's `[behavior]` (the site configuration file; `coset doctor` shows whether there is one), yours, then `~/.config/coset/projects/<name>.toml` (written by `--mine`).
* In `activate_directory` you may use `${project.root}`, `${user}`, `${project.name}`, `${project.metadata}`, `${user.home}`. It must expand to an absolute path.
* If that folder is missing or you cannot enter it, you land in the project root silently (`COSET_VERBOSE=1` prints one line). A relative path or an unknown variable prints one line and also uses the root.
* `behavior.change_directory = false` wins over everything: the shell stays put.
* The setting is read at each `coset activate`; no new shell is needed. For a project already active, run `coset reload`.

## Why can't a startup hook change my directory?
Hooks (`hooks.startup`) run as child processes. A child cannot change its parent shell's folder: a hook that runs `cd /` works inside itself and the shell still lands in the project root. Use `behavior.activate_directory`.

## Why did it fail?
| Message | Cause | What to do |
|---|---|---|
| `project 'x' is already active; deactivate it first` | another project is active here | `coset deactivate` |
| `Lmod is unavailable; run coset doctor` | `module` is not defined in this shell | source Lmod's init, then the coset adapter |
| `Python environment state has drifted (...)` on deactivate | you changed the Python environment by hand | restore it, or `coset deactivate --force` |
| `the Python environment of 'x' was changed after this shell activated it` | someone relinked it while you were active | `coset deactivate`, or `coset reload` to use the new one |
| `'project.root' is not a setting one person can change` | `--mine` takes only the keys above | edit the project (its creator) or use a listed key |

## What does this skill not cover?
Adding tools: skill `coset-modules`. Creating and sharing: `coset-create-share`. Python environments: `coset-python`.
