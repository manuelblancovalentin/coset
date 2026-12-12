# coset

> Declarative working contexts for scientific computing: bring the tools, directories and settings of a project into your shell with Lmod and an optional micromamba, conda, or mamba environment, and restore them when you leave.
> Formerly called `proj`; `coset migrate` copies your data.
> Project metadata is stored under `~/.coset/envs`.
> More information: <https://github.com/tldr-pages/tldr>.

- Add coset to the current shell's startup file (Zsh or Bash):

`coset init`

- Register the current directory as a project that uses a library and a tool suite:

`coset create {{project_name}} --use {{alpha}} --use {{flowkit}}`

- Use a library, suite, or tool in the active environment, then see what it uses:

`coset use {{name[/version]}}`

`coset use`

- Print the environments as JSON (a read-only snapshot for other programs):

`coset list --json`

- Print, as JSON, the modules and suites a person may add to a login:

`coset catalog`

- List what you can use, by category:

`coset use --list`

- Stop using a module:

`coset unuse {{name}}`

- Register the current directory as a project:

`coset create {{project_name}}`

- Register a project that every member of the shared group can activate:

`coset create {{project_name}} --shared`

- Move a private environment to the shared registry (optionally to a group, and limited to it), or back to private:

`coset share {{project_name}} {{[--group group_name] [--private]}}`

`coset unshare {{project_name}}`

- Show or change who can see and change a shared environment:

`coset access {{project_name}} {{[--owner-only|--group-writable|--private]}}`

- Activate a project environment:

`coset activate {{project_name}}`

- Show the active project and check its state:

`coset status`

- List the available modules by category (compilers, toolchains, applications):

`coset avail {{[category|name]}}`

- Show environments and available modules, or one environment's metadata:

`coset info`

- Check for a new coset version, then upgrade the installation in place:

`coset upgrade {{[--check]}}`

- Display the active or a named environment's effective metadata:

`coset info {{[--env environment_name]}}`

- Edit the active project in an interactive menu:

`coset configmenu`

- Set or read a configuration value for the active project:

`coset config {{project.description}}={{"Description"}}`

`coset config {{project.description}}`

- Remove a configuration key (for example an environment variable):

`coset config --unset environment.{{VARIABLE}}`

- List and link an existing Python environment (micromamba, conda, or mamba):

`coset python-env list`

`coset set-python-env {{environment_name}}`

- Use your own Python environment with a shared project, for you only:

`coset set-python-env --env {{name}} --mine {{environment_name}}`

- Put your own clone ahead of an installed package, for you only:

`coset config environment_paths.PYTHONPATH.prepend='["${user.home}/{{project}}/repo/src"]'`

- Copy an environment for a branch with other dependencies:

`coset create {{new_name}} --from {{project_name}} --python {{python_environment}}`

- Record the file a Python environment was built from, then check it is current:

`coset python-env stamp --env {{project_name}}`

`coset status --env {{project_name}} {{[--json] [--checkout path]}}`

- Add an Lmod dependency from a supported category:

`coset module add {{compiler|toolchain|application|project}} {{module/version}}`

- Inspect a registered project's effective environment:

`coset env show {{project_name}}`

- Deactivate the current project and restore the previous shell state:

`coset deactivate`

- Leave although the Python environment was switched by hand, or pick up a Python environment changed after activation:

`coset deactivate --force`, `coset reload`

- Delete a project environment, confirming first (the project files are kept):

`coset remove {{project_name}}`

- Copy your environments from the former name (`proj`); a dry run first, then apply:

`coset migrate`

`coset migrate --apply`
