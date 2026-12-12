# Project metadata

Managed environments live at `<registry>/<name>/project.toml`, by default
`~/.coset/envs`, or in the shared registry when created with `--shared`. The metadata
is a pointer to the actual project root, so the repository does not need a
`project.toml` and may live anywhere.

Create the starter document with:

```zsh
cd /path/to/example
coset create example
```

The complete schema is:

```toml
schema = 1

[project]
name = "example"
description = "Example development environment"
root = "/path/to/example"
shell = "zsh"

[python]
manager = "micromamba"
environment = "example"
spec = "/path/to/example/environment.yml"

[modules]
project = []
toolchain = ["cmake/3.30", "ninja/1.12"]
application = []
compiler = ["gcc/14"]

[environment]
EXAMPLE_MODE = "development"
EXAMPLE_DATA = "${project.root}/data"

[environment_paths.PYTHONPATH]
prepend = ["${user.home}/example/repo/src"]

[paths]
prepend = ["${project.root}/bin"]

[aliases]
example-root = "cd ${project.root}"

[hooks]
startup = [["./scripts/check-config"]]
shutdown = [["./scripts/stop-services"]]

[commands.build]
description = "Build the project"
command = ["./scripts/build"]
```

`project.shell` may be `zsh` or `bash`. `python.manager` may be `micromamba`,
`conda`, or `mamba`; when omitted, the configured `python_manager` applies.
`python.environment` is an environment name or an absolute prefix path; shared environments store the
prefix so that every member resolves the same environment.

`python.spec` optionally names the dependency file the Python environment is
built from (an absolute path after interpolation). `coset python-env stamp`
records its SHA-256 and the date in a `[python.stamp]` table (`sha256`, `date`,
`by`); `coset status` compares the file with that hash. coset only hashes the file;
it never builds the environment or reads inside it.

A `[derived]` table (`from`, `date`, `digest`) is written by `coset create
--from` and records which environment this one was copied from and a digest of
its definition then (ignoring the stamp), so `coset info` can say when the
original changed. Neither table is settable with `coset config`.

`[environment]` variables are set with Lmod `pushenv`: the person's previous
value comes back when the environment ends. `[environment_paths.<VARIABLE>]`
takes `prepend` and `append` arrays for list variables (`PYTHONPATH`, `PATH`,
...). Every entry must be one absolute path after interpolation (no `:`), may lie
anywhere, and is added only if the folder exists; Lmod removes just those entries
on unload. The first `prepend` entry ends up first. A variable may not be in both
tables, and names starting with `COSET_` are coset's.

`project.root` is kept exactly as written when it is an absolute path without
`..`, and it may be a symbolic link (for example a stable `/projects/atlas`
pointing into a folder you would rather not show). `coset list`, `coset info`,
`coset status`, `${project.root}`, `COSET_ROOT` and the directory coset changes to
on activation all use the path as written, so people see the link, not its
target. coset still resolves the link every time it loads the metadata, and uses
where it resolves for its checks (a `paths.prepend` entry must stay inside the
real folder) and for `coset list --json`, whose `project_root` is the resolved
folder. A path that cannot be entered by the person running coset (a folder private to
a group they are not in) makes the environment count as one they cannot read.
`coset create` still records the resolved folder; set a link with
`coset config --env NAME project.root /projects/atlas`.

Only `project.name` and `project.root` are required. Description defaults to
the name, shell defaults to Zsh, and the managed starter records the
configured Python manager without selecting an environment.

Use `coset config` for ordinary changes:

```zsh
coset config project.description="Example environment"
coset config environment.EXAMPLE_MODE=development
coset config paths.prepend='["${project.root}/bin"]'
coset config hooks.startup='[["./scripts/check-config"]]'
```

Remove a key with `--unset` (`coset config --unset environment.EXAMPLE_MODE`).
The name and the root are required and cannot be removed; a key that is not set
is an error.

Values use TOML syntax when needed. Plain unquoted text is treated as a string.
Supported generic keys are `project.description`, `project.root`,
`project.shell`, `python.manager`, `python.environment`, `python.spec`,
`paths.prepend`, `hooks.startup`, `hooks.shutdown`, `modules.<category>`,
`environment.<variable>`, `environment_paths.<variable>.prepend|append`, and
`aliases.<name>`. Dedicated helpers are preferred
for Python environments and modules.

Supported module categories are exactly `project`, `toolchain`, `application`,
and `compiler`.

Interpolation is limited to `${project.name}`, `${project.root}`,
`${project.metadata}`, and `${user.home}`. Shell expansion, command
substitution, and arbitrary environment interpolation are rejected.

Prepended paths must be absolute after interpolation and remain beneath the
project root. Hooks and future commands are argv arrays. Hooks run without a
shell. Commands are validated and displayed by `coset env show`, but execution
is deferred.

## A person's own settings for an environment

A shared (or other) environment's record is the same for every member. A member
who wants something different for themselves keeps it in their own
configuration, under the same names: `~/.config/coset/config.toml` for every
environment, and `~/.config/coset/projects/<name>.toml` for one. The second is
written by `coset config --env NAME --mine KEY=VALUE` (and read back or removed
with `--mine KEY` and `--mine --unset KEY`; `coset set-python-env --mine` is the
Python link):

```toml
schema = 1

[python]
manager = "conda"          # micromamba, conda or mamba
environment = "my-atlas"   # a name or an absolute prefix

[behavior]                 # the settings of [behavior] in config.toml
activate_directory = "${project.root}/${user}"
```

Only the keys listed in `SETTABLE` (`coset/userconfig.py`) are accepted: `python.manager`,
`python.environment` and every `behavior.*` setting. No hooks, variables or other
keys. `[python]` is read only for environments that are not the person's own,
replaces `python.manager` and `python.environment` for that person, and never
changes the shared document; `[behavior]` applies to every environment they use.
An invalid or world-writable file makes that environment unusable for that person
until it is fixed or removed (`--mine --unset`), so a typo never silently
activates the shared Python environment instead. `coset config python.environment`
still reads and writes the document's own value.

