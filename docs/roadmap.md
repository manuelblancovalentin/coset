# Roadmap

> **Everything on this page is proposed.** Commands, schemas and file formats
> shown here describe intended behavior; none of it exists unless the README or
> the manual page documents it. Milestone numbers are planning labels, not
> promises of a release.

## The product decision

A researcher should be able to say "work on the synthesis flow of project
`orbit`" from any directory. COSET should select the right source checkout,
toolchain, Python runtime if needed, paths, variables, aliases and lifecycle
actions for that terminal. A batch job should be able to request the same
context without inheriting an arbitrary interactive shell.

The unit a person selects is a **working context**. A project can offer several
contexts, two contexts can share a checkout, and a context can span several
repositories. The Git branch, the Python prefix and the working directory are
independent inputs. External registries stay supported, and so do projects with
no Python at all.

The test for every item below is whether it is easier and safer than keeping a
site modulefile, a shell function and Conda hooks per project. Capabilities
that need those systems coordinated come first. Dependency solving,
installation, source control, scheduling, containers and workflow graphs stay
with the tools that already do them.

## What is known about today's behavior

From a static review of the last release under the old name (0.10.1). Reconfirm
against the current commit before acting on any of it; no live-site tests were
part of the review.

| Where | Existing behavior | Consequence for the roadmap |
|---|---|---|
| `coset activate` of another project while one is active | Rejected. A changed Python record for the same project has its own reload path. | Add explicit switching. Keep today's activation behavior first. |
| The generated Lua module (`modulefile.materialize`) | One path per project name, one temporary path, a separate digest file. | Concurrent writers can interfere. Test whether regenerating a module affects unloading an older activation on supported Lmod versions (a hypothesis). |
| Hooks (`_hook`) | The hook's argv is resolved again from the registry at the time it runs, so a definition that changed or was removed can skip or alter shutdown. Hooks run as child processes. | A newer revision can supply the shutdown commands of an older activation. Pin the resolved cleanup instructions. A child process cannot change the parent's aliases, but external effects can outlive it. |
| Deactivation | The manager and environment are recorded; identity and Conda stack depth are checked; Python can be left before Lmod's unload fails. | Extend the recorded-state approach to everything the tool owns. Support recovery after a partial teardown. |
| `create --from`, `status`, `python-env stamp` | Derivation metadata, drift reporting and build stamps already exist. | Extend these. A digest of a specification file does not establish that installed packages are equal. |

## 1. The lifecycle contract (first)

Separate four identities:

1. **Project**: a named workspace with roots, repositories, resources and
   profiles.
2. **Revision**: an immutable definition, including the inputs of the
   components it uses and a schema version.
3. **Resolution**: the selected profile, user and host overrides, concrete
   providers, paths, module versions, source identities and the expanded
   hook argv.
4. **Session**: a shell's or a job's use of one resolution, including the
   baseline, the steps completed and the cleanup progress.

Store generated artifacts under immutable, digest-specific paths, with unique
temporary files and atomic publication. Keep an active revision reachable while
any session or queued job refers to it. Keep definition and resolution digests
apart: a digest pins a description, not the mutable software behind a path.
Never persist secrets. Keep session data private, and treat a shared definition
as executable input: require review of changed executable content before it
runs under another user's identity, and record hook script identity where
feasible.

Track the exact state the tool owns: displaced login modules, path entries,
aliases, the previous working directory, prompt settings, and the Python
manager, prefix and depth. Record prior values wherever restoration is promised,
and tell *absent* from *empty*. Prefer refusing a conflicting edit with a
precise diagnostic over overwriting an unrelated change by the person. Document
what `--force` means. Treat irreversible hook effects explicitly; never promise
universal rollback.

**Acceptance gate.** In Bash and Zsh: enter context A in terminal 1, change or
remove its definition in terminal 2, then leave in terminal 1. The original
cleanup plan runs, no newer hooks execute, and the managed state returns to the
baseline. Cover concurrent materialization, a failing hook, a missing
directory, preloaded dependencies, alias collisions, manager drift, a failed
module unload and a cleanup retry, with a real Lmod run next to mocked
failures.

## 2. Switching as the primary interaction

```sh
coset switch orbit
coset switch atlas:hls          # a profile of another project
coset switch -                  # the previous context (--previous)
coset switch --no-cd atlas:sim
coset switch --list
```

History is per shell. B is resolved and checked before A is touched
(directory access, providers, source constraints, trust). A's pinned
resolution, working subdirectory and baseline are captured; A is left, B is
entered, and history is updated only on success. If B fails, completed steps are
unwound and re-entering A is attempted when it is safe. If cleanup or
restoration fails, report the observed state, the completed steps and recovery
instructions; do not blindly replay hooks that are not idempotent.

`A → B → deactivate` returns to the baseline from before A. `switch -`
restores the previous context and its last valid subdirectory, falling back to
its root with a warning. Reload stays distinct from switching. A direct
shorthand (`coset orbit`, `coset -`) is considered, with explicit commands kept
for scripts; names such as `status`, `run` or `switch` must stay reachable and
no valid existing project name may break.

Tests: A → B → A, an invalid B, a partial B, a failed restoration, a deleted
subdirectory, two independent `tmux` panes.

## 3. Git-aware contexts

Start with **branch validation**; then optional profile selection and worktree
resolution. Changing source must be explicit: a branch switch in a shared
checkout affects every process that reads it, whatever its shell environment.

```toml
# illustrative only
[repositories.main]
path = "~/research/orbit"

[profiles.paper]
repository = "main"
allowed_branches = ["paper-b", "paper-b/*"]
on_mismatch = "error"

[profiles.debug]
repository = "main"
worktree = "~/worktrees/orbit-debug"
allowed_branches = ["debug/*"]
on_mismatch = "warn"
```

- Match full short branch names with documented glob semantics (say whether a
  wildcard crosses slashes). Ambiguous automatic profile matches are rejected;
  explicit profile selection still validates its constraints.
- Tell apart a missing repository, a detached HEAD, an unborn branch, a dirty
  checkout and a mismatch. Allow an explicitly pinned commit in detached mode.
  Record the resolved commit and the dirty state per repository: a branch name
  is mutable.
- Observe and validate by default. Never check out, reset, stash, clean, fetch
  or discard anything implicitly. Prefer selecting an existing worktree;
  creating one is an explicit action that uses Git and its ownership checks.
- Revalidate on `status` and before a job starts; report source drift when a
  person runs Git by hand; never change an active shell's profile silently. A
  queued job that needs stable source uses an isolated pinned checkout or fails
  on mismatch.
- Tests: two terminals on different worktrees, two contexts sharing a checkout,
  branch movement after submission, Git missing, dirty files, a detached HEAD,
  conflicting rules.

## 4. Profiles, composition and navigation

Profiles such as `atlas:cpu`, `atlas:gpu`, `orbit:training`, `orbit:hls` and
`orbit:sim|synth|pnr` are illustrative. The name grammar has to be checked
before a separator is reserved; an explicit `--profile` form is provided.

Reusable components (a compiler, a CUDA version, a vendor tool, a technology
kit) become shared definitions. Resolution is deterministic, detects cycles and
incompatible tool families, and says which layer supplied each value. Merging
is defined per field: ordered path entries are de-duplicated, incompatible
compiler requirements are rejected, conflicting scalars need an explicit
override. Group ownership and personal overrides are preserved, and a personal
choice never bypasses a mandatory project constraint.

Named source, hardware, paper, dataset, scratch and results locations support
`coset cd hardware`, `coset cd results` and status across repositories. Private
host paths stay out of shared definitions where practical. Linking directories is
opt-in, trust-aware and unambiguous when contexts share one.

## 5. Inspection, variants and history

| Operation | Contract |
|---|---|
| `status [--json]` | Show the requested definition, the activated resolution and the observed state separately: revisions, commits, dirty state, modules, Python, resources, actionable drift. Mark unknown checks as unknown. |
| `diff` | Observed state against the activation record. |
| `diff A B` | Definitions or resolved selections, with the mode labelled. |
| `diff --upstream`, `diff --locked` | A derivative against its parent, or a resolution against its manifest. |
| `snapshot`, `log`, `restore REV` | Immutable definition history. Restore creates a new revision and never alters a running session, Git files or installed software. |
| `derive NAME`, `switch -c NAME` | Reuse the existing copy and lineage logic (`create --from`). Say which resources stay shared; `--clone-python` and `--worktree` make independent copies where supported. |

Prefer `derive` for copying a context once Git branches are first-class. Show the
parent revision and origin. A recipe that refers to a mutable Python prefix
still shares it. Use Git, or a small snapshot store, for definition history.

## 6. Non-interactive execution and job runners

```sh
coset resolve orbit --json
coset run orbit -- python train.py
coset run atlas:hls -- vendor_tool -f build.tcl
coset run orbit:sim -- make test
```

Resolve in a child execution environment without modifying the caller. Provide
a documented clean baseline, an explicit inheritance policy, the working
directory, signal forwarding, exit-status propagation and cleanup on failure.
Pass argv directly; shell aliases are not executables, and shell evaluation
must be explicit. Define the hook policy for unattended runs. JSON is
versioned, diagnostics go to stderr.

For a job runner (Slurm, cron, or a tool such as nodus), capture a manifest at
submission and verify it at launch; late binding is an explicit alternative.
Record the context revision, the providers selected, source identities,
overrides and the verification result with the job. The runner owns supervision,
retries, logs and scheduling. A possible shape is
`nodus submit -- coset run orbit -- python train.py`; the runner's interface has
to be confirmed before this is documented as working. Named tasks may follow as
thin command definitions, after `run` is stable.

Tests: a clean non-login shell, a different active context, inside `tmux`, under
a batch allocation, and a missing provider initialization giving a useful error.

## 7. Reproducibility and publication

- `freeze` records the definition and resolution digests, full module names,
  software build identities where available, Python packages and interpreter,
  executable versions, Git commits and local modifications, dataset references
  with optional checksums, the platform and the invocation.
- `verify` tells *equal*, *changed*, *missing*, *inaccessible* and *unknown*
  apart, checking real installations where it can. Pinning a Lua path cannot
  freeze a vendor installation.
- `reproduce` rebuilds only what is supported and reports what is unmet. It
  keeps definition identity, availability, reconstruction and scientific
  agreement separate.
- `export --format research-bundle` writes a reviewed bundle: the project TOML,
  a lock manifest, software, source and dataset inventories, checksums,
  `CITATION.cff` and `REPRODUCE.md`. Secrets, sensitive paths, license endpoints
  and proprietary content are stripped by default. A hash of a dirty tree cannot
  reconstruct a patch; patches are included only after explicit review.

## 8. Portability and order of work

Linux, Lmod, Bash and Zsh remain the reference implementation. The
lightweight standard-library core and the isolated optional interface stay, and
so does independence from the project's own interpreter. Capability-based
providers (shell-native execution, other Python environments, optional
Apptainer) resolve host-specific paths and providers for a cluster, a
workstation and a laptop, and report an unavailable tool instead of
silently substituting an incompatible version.

| Planning label | Exit criterion |
|---|---|
| 0.11 | The immutable-cleanup and concurrent-shell regression suite passes. |
| 0.12 | Switching and recovery pass fault-injection tests. |
| 0.13 | Profiles, Git validation, context derivation, status and diff work together. |
| 0.14 | Child execution and the JSON contracts pass a job-runner and a batch smoke test. |
| 0.15 | Components, worktrees and multi-repository navigation resolve deterministically. |
| 0.16 | Freeze, verification, history and a redacted research export round-trip. |
| 0.17 | Alternate providers report their capabilities and pass the common lifecycle tests. |
| 1.0 | Stable schema, CLI and migration guide, packaging, documentation and a supported-platform matrix. |

Packaging for PyPI is prepared in parallel and earlier. It must be verified that
the installed distribution contains the shell adapters and assets, that
initialization works with the chosen interpreter strategy, and that installing
never shadows the geospatial PROJ command. The migration tests of
[migration.md](migration.md) are release gates.

## The first engineering task after the rename

Reproduce the two-terminal revision change and the shutdown-hook mismatch with
harmless fixtures, and write the failing tests before changing storage. Specify
session ownership, cleanup recovery, shared-definition trust and migration.
Demonstrate: activation, a definition edit in another terminal, and the clean
deactivation of the original session. Report observations separately from
suspected failure modes. This lifecycle test comes before any cross-project
switching.
