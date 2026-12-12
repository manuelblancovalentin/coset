# Moving from `proj` to `coset`

`coset` is the tool that was called `proj` (up to 0.10.1). The data model,
the metadata format and the interaction are the same; the identifiers moved
(see the table in [naming.md](naming.md)). This page is the migration guide:
what to do as a person, what to do as an administrator, what keeps working,
and how to go back.

Nothing is migrated by installing coset. Nothing is changed without
`--apply`, and nothing that belonged to the old tool is removed.

## As a person

1. Install coset (an administrator may have done it). It is a separate
   installation from the old one.
2. See what would happen:

   ```sh
   coset migrate
   ```

   It is a dry run. It lists what would be copied, the files that differ on
   both sides, the startup files it would rewrite, and what it only reports.
3. Apply it:

   ```sh
   coset migrate --apply
   ```

4. Open a new shell. `coset activate NAME`, `coset status` and
   `coset deactivate` work as `proj` did.

### What is copied

| From | To | Notes |
|---|---|---|
| `~/.proj/envs/` (the private registry) | `~/.coset/envs/` | whole environment folders; each `project.toml` is copied last |
| `~/.config/proj/config.toml` | `~/.config/coset/config.toml` | |
| `~/.config/proj/projects/*.toml` | `~/.config/coset/projects/` | your own settings for single environments; modes (`0600`) and the folder (`0700`) are kept |
| `~/.proj/overrides/` (0.9.0) | `~/.coset/overrides/` | still read and folded into your settings on the next write |

Contents are copied byte for byte, with their permissions (and group, where
you may keep it). Writes go through a temporary file and a rename. If your old
configuration moved the registry (`registry = "..."`), that registry is not
yours to copy: it stays where it is, and the copied configuration keeps
pointing at it.

The old directories are **never modified**. That is what lets a shell opened
before the rename keep working (see below). Delete them yourself when you no
longer need them.

### What is rewritten

Only the block that `coset init` owns in a startup file. The old block
(`# >>> proj initialize >>>` … `# <<< proj initialize <<<`) is replaced by the
new one (`coset initialize`), in `~/.zshrc` and `~/.bashrc` or the files you
name with `--rc FILE`. Everything else in those files is left as it is; the
file keeps its permissions; a backup is kept. `--no-startup` skips this.
`coset init` does the same replacement when you run it yourself, and so does
`coset init --reverse`.

### What is only reported

- **References to the former tool inside your environments** (a hook that runs
  `/opt/proj/bin/…`, an alias or variable that mentions `proj` or a `PROJ_…`
  variable). They are copied as written and listed with their location, so you
  decide what to do. COSET never edits your hooks.
- **Variables of the old name that are still set** (`PROJ_HOME`,
  `PROJ_CONFIG`, …). COSET ignores every `PROJ_*` variable; each is listed with
  its new name (`COSET_HOME`, …).
- **The old cache** (`~/.cache/proj`) is left alone; coset builds its own.
- **Shared registries and site configuration** belong to the site and are not
  touched (see "As an administrator").

### Conflicts

When both sides hold a different file of the same name (for example you
already created an environment with the same name in coset):

| `--conflicts` | Effect |
|---|---|
| `abort` (default) | nothing is written; the files are listed |
| `skip` | keep the coset file; copy the rest |
| `replace` | use the old file; the coset file is backed up first |

### Idempotence, records and rollback

Running `coset migrate --apply` again finds everything in place and does
nothing (no new record). Every change is recorded, with the backups of what it
replaced, in `~/.coset/migrations/<id>/` (private, `0700`).

```sh
coset migrate --history             # the migrations that were applied
coset migrate --rollback            # undo the latest one
coset migrate --rollback --force    # also remove files that changed since
```

Rollback removes what the migration created, puts back what it replaced, and
restores the startup files. A file you changed after the migration is kept
(and said so) unless you use `--force`; a rollback that kept something can be
finished by running it again with `--force`.

## Shells and sessions opened before the upgrade

A shell that loaded the old integration and has an environment active keeps
everything it needs: the old code, the old registry, the old generated module.
Leave the environment there with the old command (`proj deactivate`) from the
old installation, which stays where it was. Nothing in coset removes or edits
it.

- The new adapters **do not load into a shell that already has the old
  integration**: two integrations in one shell would fight over the prompt, the
  completion and the active-environment state. Open a new shell to use coset
  (the adapter says so in an interactive shell).
- `coset activate` refuses in a shell that holds an environment of the old tool
  (`PROJ_ACTIVE`), and says what to do. `coset doctor` reports it too.
- Two terminals can run the old and the new tool at the same time, each with
  its own environment.
- A `tmux` pane opened before the upgrade is such a shell: leave its
  environment with `proj deactivate`, then start a new pane or shell.

When no shell opened before the rename is left, remove the old installation.

## As an administrator

- **Install coset in its own directory** (default `/opt/coset`). The installer
  refuses to write into an installation of the former name (it recognises
  `.proj-install`) and says so; leave `/opt/proj` in place while people still
  have shells opened before the rename.
- **Carry the site configuration over** once, without re-answering questions:

  ```sh
  sh install.sh --import-config /opt/proj
  ```

  The file is copied as it is (its keys did not change). The shared registry it
  names, its group and its modes stay as they are, so shared environments keep
  working for both tools. An existing configuration is never overwritten.
- `coset upgrade` upgrades an installation of coset; it does not upgrade
  `/opt/proj`. If an old `proj upgrade` is run against the renamed repository
  it installs the new `install.sh`, which refuses the old prefix with the
  instructions above.
- **System-wide startup files** that source the old adapter
  (`…/shell/init.zsh` of the old installation) keep loading the old tool. Point
  them at the new adapter, or replace the block with `coset init --rc FILE`
  (as root, for a system file). Until then each shell gets the old integration,
  and the new one stays out of the way.
- **Site profiles** that define `_proj_render_info` (the hook that draws
  `proj info`) rename it to `_coset_render_info`, and source the new adapter
  (`…/shell/init.bash` of the coset installation) in place of the old one.
- **Machine-readable consumers** (`coset list --json`, `coset catalog`,
  `coset status --json`) now carry `schema` 2: the key `proj_version` is
  `coset_version`. See [machine-readable.md](machine-readable.md).
- Variables that mention the old name in service files or profiles
  (`PROJ_HOME`, `PROJ_SHARED_REGISTRY`, …) are ignored by coset; set the
  `COSET_*` ones.

## What does not change

- `project.toml` documents, project names, shared registries, group
  permissions, personal per-environment settings and recipe semantics.
- The generated Lmod modules stay in the `project/` namespace, so an Lmod site
  that lists `project/…` modules sees the same names.
- The old installation is never touched by coset, and can be removed whenever
  you like.

## If something is wrong

| Symptom | Likely cause | What to do |
|---|---|---|
| `coset list` shows nothing | not migrated yet | `coset migrate` (dry run), then `--apply`; `coset doctor` shows the `former name` line |
| `coset migrate` stops with "differ on both sides" | the same environment exists in both places | `--conflicts skip` or `replace` |
| New shell says "the former proj integration is loaded" | a startup file still sources the old adapter | `coset migrate --apply` (or `coset init --rc FILE`) to replace the block; then a new shell |
| `coset activate` says the shell holds an environment of the former tool | it was activated with `proj` in this shell | `proj deactivate` from the old installation, or open a new shell |
| `proj` is not found after the rename | the old installation is gone, or was never on this `PATH` | use `coset`; coset installs no `proj` |
| A hook still runs `proj …` | hooks are copied as written | edit the document (its path is in `coset info --env NAME`); `coset migrate` lists the places |
