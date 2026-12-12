# Parent-shell lifecycle shared by the Zsh and Bash adapters.
#
# The sourcing adapter defines COSET_TOOL_ROOT, COSET_SHELL_NAME,
# _coset_is_function, and _coset_cd first. Everything here is portable between
# Bash and Zsh, and sourcing it starts no subprocess. Functions that run under
# Zsh begin with `emulate -L zsh` so user options cannot change their meaning.

: "${COSET_EXECUTABLE:=$COSET_TOOL_ROOT/bin/coset}"
: "${COSET_GLOBAL_BIN:=${COSET_TOOL_ROOT%/*}/bin}"
: "${COSET_GLOBAL_MAN:=${COSET_TOOL_ROOT%/*}/share/man}"
: "${COSET_GLOBAL_SHARE:=${COSET_TOOL_ROOT%/*}/share}"

# Prefer a public link layout (such as /tools/bin) when it exposes this very
# checkout; otherwise use the installation's own directories.
if [ "$COSET_GLOBAL_BIN/coset" -ef "$COSET_TOOL_ROOT/bin/coset" ]; then
  COSET_BIN_DIR=$COSET_GLOBAL_BIN
else
  COSET_BIN_DIR=$COSET_TOOL_ROOT/bin
fi
if [ "$COSET_GLOBAL_MAN/man1/coset.1" -ef "$COSET_TOOL_ROOT/share/man/man1/coset.1" ]; then
  COSET_MAN_DIR=$COSET_GLOBAL_MAN
else
  COSET_MAN_DIR=$COSET_TOOL_ROOT/share/man
fi
if [ "$COSET_GLOBAL_SHARE/tldr/pages/common/coset.md" -ef \
     "$COSET_TOOL_ROOT/share/tldr/pages/common/coset.md" ]; then
  COSET_DATA_DIR=$COSET_GLOBAL_SHARE
else
  COSET_DATA_DIR=$COSET_TOOL_ROOT/share
fi

# _coset_prepend_path VARIABLE DIRECTORY [SUFFIX_WHEN_EMPTY]
_coset_prepend_path() {
  local current
  eval "current=\${$1-}"
  case ":$current:" in
    *":$2:"*) return 0 ;;
  esac
  if [ -n "$current" ]; then
    export "$1=$2:$current"
  else
    export "$1=$2${3-}"
  fi
}

# Only a checkout or an installation made by install.sh has a bin/ of its own to
# put on the paths. Installed as a Python package (pipx, uv tool, pip), the
# package manager already placed `coset` on PATH, and its manual is shared data
# beside the environment; there is nothing to add, and COSET_EXECUTABLE (set by
# `coset shell-init`) names the command that was installed.
if [ -x "$COSET_TOOL_ROOT/bin/coset" ]; then
  _coset_prepend_path PATH "$COSET_BIN_DIR"
  # An empty MANPATH component asks man-db to retain its system defaults.
  _coset_prepend_path MANPATH "$COSET_MAN_DIR" ":"
  # TLDR clients discover system pages beneath $XDG_DATA_DIRS/tldr.
  _coset_prepend_path XDG_DATA_DIRS "$COSET_DATA_DIR" ":/usr/local/share:/usr/share"
fi

_coset_log_ok() {
  if _coset_is_function ok; then
    ok "$@"
  else
    printf ' ✅ - %s\n' "$*"
  fi
}

_coset_log_info() {
  if _coset_is_function info; then
    info "$@"
  else
    printf ' ℹ️ - %s\n' "$*"
  fi
}

_coset_log_error() {
  if _coset_is_function error; then
    error "$@" >&2
  else
    printf ' ❌ - %s\n' "$*" >&2
  fi
}

# Install the short spelling after startup files have initialized micromamba.
# An earlier alias breaks parsing of micromamba's generated dormant mamba()
# branch even when the executable itself is named micromamba. A real mamba
# (alias, function, or command, as Miniforge provides) is never shadowed.
_coset_setup_mamba_alias() {
  if ! command -v mamba >/dev/null 2>&1 &&
     { _coset_is_function micromamba || command -v micromamba >/dev/null 2>&1; }; then
    alias mamba=micromamba
  fi
}

_coset_cli() {
  local module_function=0
  _coset_is_function module && module_function=1
  COSET_SHELL_INTEGRATION=$COSET_SHELL_NAME COSET_MODULE_FUNCTION=$module_function \
    command "$COSET_EXECUTABLE" "$@"
}

_coset_clear_shell_state() {
  unset COSET_PREVIOUS_PWD COSET_MAMBA_SHLVL_BEFORE COSET_LOGIN_MODULES
  _coset_prompt_end
}

# Prompt tokens. While an environment is active the prompt marker may carry a
# few small emoji, each shown while an environment variable is set (the Python
# token while CONDA_PREFIX is, the wolf token while WOLF_ACTIVE_ENV is). The
# table comes from coset's configuration and is passed in at activation; the
# adapters evaluate it at every prompt with shell builtins only, so a
# `conda activate` or `wolf activate` typed inside the environment shows up at
# the next prompt. The table is exported as COSET_PROMPT_TABLE (one
# `name|emoji|plain|VARIABLE` row per line) so a shell started inside the
# environment draws the same tokens; COSET_PROMPT_TOKENS lists the token names
# coset draws, for other tools (a tool that draws its own marker hides it while
# its name is listed). Both exist only while an environment is active and coset
# is the one drawing the marker.
#
# Inside an environment the Python manager's own "(environment)" prefix is
# switched off (CONDA_CHANGEPS1 for conda and mamba, MAMBA_CHANGEPS1 for
# micromamba), and only while the python token is there to say the same thing.
# The person's own values come back when the environment ends; a prefix already
# in the prompt before activation is not touched.

# Whether coset will draw the marker: COSET_PROMPT=off leaves the prompt alone,
# and in Zsh a framework that draws the badge itself (dots) takes over.
_coset_prompt_drawn() {
  case ${COSET_PROMPT-auto} in off|never|0) return 1 ;; esac
  if [ -n "${ZSH_VERSION-}" ] && _coset_is_function dots_prompt_apply; then
    case ${DOTS_PROMPT:-always} in never|0) ;; *) return 1 ;; esac
  fi
  return 0
}

# Succeeds when the tokens should be written in ASCII: the person asked for it
# (COSET_PLAIN_PROMPT), the terminal is the Linux console or "dumb", or the
# locale is not UTF-8.
_coset_prompt_is_plain() {
  case ${COSET_PLAIN_PROMPT-} in ''|0|off|no|false) ;; *) return 0 ;; esac
  case ${TERM-} in linux|dumb) return 0 ;; esac
  case ${LC_ALL:-${LC_CTYPE:-${LANG-}}} in
    *[Uu][Tt][Ff]-8*|*[Uu][Tt][Ff]8*) return 1 ;;
  esac
  return 0
}

# Set _coset_prompt_text to the tokens to show now, separated by spaces.
_coset_prompt_tokens() {
  _coset_prompt_text=
  [ -n "${COSET_PROMPT_TABLE-}" ] || return 0
  local rest=$COSET_PROMPT_TABLE row name glyph plain variable value text= use_plain=0
  local nl='
'
  _coset_prompt_is_plain && use_plain=1
  while [ -n "$rest" ]; do
    row=${rest%%"$nl"*}
    case $rest in
      *"$nl"*) rest=${rest#*"$nl"} ;;
      *) rest= ;;
    esac
    name=${row%%|*}; row=${row#*|}
    glyph=${row%%|*}; row=${row#*|}
    plain=${row%%|*}; variable=${row#*|}
    case $variable in ''|[0-9]*|*[!A-Za-z0-9_]*) continue ;; esac
    eval "value=\${$variable-}"
    [ -n "$value" ] || continue
    if [ "$use_plain" = 1 ] || [ -z "$glyph" ]; then glyph=$plain; fi
    text=${text:+$text }$glyph
  done
  _coset_prompt_text=$text
}

# A plain shell variable, never exported: used for the person's own values that
# are put back when the environment ends.
_coset_unexport() {
  if [ -n "${ZSH_VERSION-}" ]; then typeset -g +x "$1"; else export -n "$1"; fi
}

_coset_prompt_begin() {
  [ -n "${ZSH_VERSION-}" ] && emulate -L zsh
  local table=${1-} hide_prefix=${2-1} variable names= row rest nl='
'
  _coset_prompt_end
  [ -n "$table" ] || return 0
  _coset_prompt_drawn || return 0
  export COSET_PROMPT_TABLE=$table
  rest=$table
  while [ -n "$rest" ]; do
    row=${rest%%"$nl"*}
    case $rest in
      *"$nl"*) rest=${rest#*"$nl"} ;;
      *) rest= ;;
    esac
    names=${names:+$names }${row%%|*}
  done
  export COSET_PROMPT_TOKENS=$names
  case " $names " in *" python "*) ;; *) return 0 ;; esac
  [ "$hide_prefix" = 1 ] || return 0
  for variable in CONDA_CHANGEPS1 MAMBA_CHANGEPS1; do
    eval "if [ \"\${$variable+set}\" = set ]; then _COSET_SAVED_$variable=\"set:\$$variable\"; else _COSET_SAVED_$variable=unset; fi"
    _coset_unexport "_COSET_SAVED_$variable"
    export "$variable=false"
  done
}

_coset_prompt_end() {
  [ -n "${ZSH_VERSION-}" ] && emulate -L zsh
  local variable saved
  for variable in CONDA_CHANGEPS1 MAMBA_CHANGEPS1; do
    eval "saved=\${_COSET_SAVED_$variable-}"
    case $saved in
      set:*) export "$variable=${saved#set:}" ;;
      unset) unset "$variable" ;;
    esac
    unset "_COSET_SAVED_$variable"
  done
  unset COSET_PROMPT_TABLE COSET_PROMPT_TOKENS
}

# Remember which modules the login had loaded, for _coset_restore_login_modules.
# The record is a plain shell variable, deliberately not exported: it must not
# reach the tools and hooks that run in this shell. It is replaced (never
# appended to) at each activation, which only happens with no environment
# active, and it is dropped when the environment ends; it can be no larger than
# the limit below, so a very long login is not remembered rather than kept.
_coset_record_login_modules() {
  unset COSET_LOGIN_MODULES
  [ -n "${LOADEDMODULES-}" ] || return 0
  if [ "${#LOADEDMODULES}" -gt 4096 ]; then
    _coset_log_info 'Your login has too many modules to remember; they will not be restored on deactivate'
    return 0
  fi
  COSET_LOGIN_MODULES=$LOADEDMODULES
  # `set -a` would export the assignment above.
  if [ -n "${ZSH_VERSION-}" ]; then typeset -g +x COSET_LOGIN_MODULES; else export -n COSET_LOGIN_MODULES; fi
}

# Put back the modules the login had loaded that an environment displaced.
# Lmod swaps another version of a tool, or another member of its family, in
# silently and does not remember what it replaced, so without this the login's
# own choice (from the site defaults or a person's own login config) would be
# lost when the environment is deactivated.
_coset_restore_login_modules() {
  [ -n "${COSET_LOGIN_MODULES-}" ] || return 0
  local rest=$COSET_LOGIN_MODULES name
  while [ -n "$rest" ]; do
    name=${rest%%:*}
    case $rest in
      *:*) rest=${rest#*:} ;;
      *) rest= ;;
    esac
    case ":${LOADEDMODULES-}:" in
      *":$name:"*) ;;
      *) module load "$name" >/dev/null 2>&1 || _coset_log_info "could not restore $name" ;;
    esac
  done
  return 0
}

# Choose the shell function that activates environments for a manager
# (micromamba, conda, or mamba) and store it in _coset_python_command. mamba 2
# activates only after `mamba shell init`; without it, conda's function manages
# the same environments.
_coset_select_python_command() {
  if _coset_is_function "$1"; then
    _coset_python_command=$1
  elif [ "$1" = mamba ] && _coset_is_function conda; then
    _coset_python_command=conda
  else
    return 1
  fi
}

# Environments are recorded by name or, for shared projects, by prefix path.
_coset_mamba_active() {
  case $1 in
    /*) [ "${CONDA_PREFIX-}" = "$1" ] ;;
    *) [ "${CONDA_DEFAULT_ENV-}" = "$1" ] ;;
  esac
}

_coset_rollback_activation() {
  local project_name=$1 module_name=$2 module_path=$3 mamba_env=$4
  local python_manager=${5:-micromamba}
  if [ -n "$mamba_env" ] && _coset_mamba_active "$mamba_env" &&
     _coset_select_python_command "$python_manager"; then
    "$_coset_python_command" deactivate >/dev/null 2>&1
  fi
  module unload "$module_name" >/dev/null 2>&1
  _coset_restore_login_modules
  module unuse "$module_path" >/dev/null 2>&1
  [ -n "${COSET_PREVIOUS_PWD-}" ] && _coset_cd "$COSET_PREVIOUS_PWD"
  _coset_clear_shell_state
}

_coset_activate() {
  [ -n "${ZSH_VERSION-}" ] && emulate -L zsh
  local project_name=$1 project_root=$2 module_name=$3 module_path=$4
  local mamba_env=$5 metadata=$6 change_directory=$7 run_hooks=$8
  local python_manager=${9:-micromamba} restore_login=${10:-1}
  local prompt_table=${11-} hide_prefix=${12:-1}
  local previous_pwd=$PWD
  local previous_shlvl=${CONDA_SHLVL:-0}

  if ! _coset_is_function module; then
    _coset_log_error 'Lmod is unavailable; run `coset doctor`'
    return 2
  fi
  if [ -n "${COSET_ACTIVE-}" ]; then
    _coset_log_error \
      "Project '$COSET_ACTIVE' is already active; deactivate it first"
    return 2
  fi

  module use "$module_path" || return
  if [ "$restore_login" = 1 ]; then _coset_record_login_modules; else unset COSET_LOGIN_MODULES; fi
  if ! module load "$module_name"; then
    _coset_restore_login_modules
    unset COSET_LOGIN_MODULES
    module unuse "$module_path" >/dev/null 2>&1
    return 2
  fi

  export COSET_PREVIOUS_PWD=$previous_pwd
  export COSET_MAMBA_SHLVL_BEFORE=$previous_shlvl
  _coset_prompt_begin "$prompt_table" "$hide_prefix"

  if [ -n "$mamba_env" ]; then
    if ! _coset_select_python_command "$python_manager"; then
      _coset_log_error \
        "$python_manager shell integration is unavailable; initialize it in your startup file"
      _coset_rollback_activation \
        "$project_name" "$module_name" "$module_path" "$mamba_env" "$python_manager"
      return 2
    fi
    if ! "$_coset_python_command" activate "$mamba_env"; then
      _coset_rollback_activation \
        "$project_name" "$module_name" "$module_path" "$mamba_env" "$python_manager"
      return 2
    fi
  fi

  if [ "$change_directory" = 1 ] && ! _coset_cd "$project_root"; then
    _coset_rollback_activation \
      "$project_name" "$module_name" "$module_path" "$mamba_env" "$python_manager"
    return 2
  fi

  if [ "$run_hooks" = 1 ] && ! _coset_cli _hook startup "$project_name"; then
    _coset_cli _hook shutdown "$project_name" >/dev/null 2>&1
    _coset_rollback_activation \
      "$project_name" "$module_name" "$module_path" "$mamba_env" "$python_manager"
    return 2
  fi

  _coset_log_ok "Project '$project_name' activated 🚀"
}

# The environment is left with what this shell recorded at activation (the CLI
# passes the module's own COSET_MAMBA_ENV), so a project whose Python record was
# changed since is still left cleanly. Only a Python environment that is not the
# recorded one (changed by hand) is refused, naming what differs; --force
# leaves anyway and keeps hands off whatever Python environment is active.
_coset_deactivate() {
  [ -n "${ZSH_VERSION-}" ] && emulate -L zsh
  local project_name=$1 module_name=$2 module_path=$3
  local mamba_env=$4 metadata=$5 change_directory=$6
  local python_manager=${7:-micromamba} quiet=${8:-0} force=${9:-0}
  local previous_pwd=${COSET_PREVIOUS_PWD-}
  local expected_shlvl=${COSET_MAMBA_SHLVL_BEFORE:-0}
  local python_problem= leave_python=0 current_env

  if [ "${COSET_ACTIVE-}" != "$project_name" ]; then
    _coset_log_error 'Active project state has drifted; run `coset status`'
    return 2
  fi
  if [ -n "$mamba_env" ]; then
    leave_python=1
    if ! _coset_mamba_active "$mamba_env"; then
      case $mamba_env in
        /*) current_env=${CONDA_PREFIX-} ;;
        *) current_env=${CONDA_DEFAULT_ENV-} ;;
      esac
      python_problem="this shell has ${current_env:-no Python environment} active, expected $mamba_env"
      leave_python=0
    elif [ "${CONDA_SHLVL:-0}" -ne $(( expected_shlvl + 1 )) ]; then
      python_problem="the Python environment level is ${CONDA_SHLVL:-0}, expected $(( expected_shlvl + 1 ))"
      # Still the recorded environment: with --force one level is left.
    fi
    if [ -n "$python_problem" ] && [ "$force" != 1 ]; then
      _coset_log_error \
        "Python environment state has drifted ($python_problem); restore it, or run \`coset deactivate --force\` to leave anyway"
      return 2
    fi
    if [ -n "$python_problem" ]; then
      _coset_log_info "Forced: $python_problem"
      [ "$leave_python" = 1 ] || _coset_log_info 'The Python environment is left as it is'
    fi
    if [ "$leave_python" = 1 ] && ! _coset_select_python_command "$python_manager"; then
      if [ "$force" = 1 ]; then
        _coset_log_info "$python_manager shell integration is unavailable; the Python environment is left as it is"
        leave_python=0
      else
        _coset_log_error "$python_manager shell integration is unavailable"
        return 2
      fi
    fi
  fi

  if ! _coset_cli _hook shutdown "$project_name"; then
    if [ "$force" = 1 ]; then
      _coset_log_info 'The shutdown hook failed; continuing'
    else
      return 2
    fi
  fi

  if [ "$leave_python" = 1 ] && ! "$_coset_python_command" deactivate; then
    if [ "$force" = 1 ]; then
      _coset_log_info "$python_manager deactivation failed; continuing"
    else
      _coset_log_error "$python_manager deactivation failed"
      return 2
    fi
  fi
  if ! module unload "$module_name"; then
    _coset_log_error 'Lmod project unload failed'
    return 2
  fi
  _coset_restore_login_modules
  module unuse "$module_path" >/dev/null 2>&1
  _coset_clear_shell_state

  if [ "$change_directory" = 1 ] && [ -n "$previous_pwd" ] && [ -d "$previous_pwd" ]; then
    _coset_cd "$previous_pwd"
  fi
  [ "$quiet" = 1 ] || _coset_log_ok "Project '$project_name' deactivated ✨"
}

# Leave and enter the active environment again, for a project whose record
# changed under this shell. The directory the person is in stays; a later
# `coset deactivate` still returns to where they were before the first activation.
_coset_reload() {
  [ -n "${ZSH_VERSION-}" ] && emulate -L zsh
  local project_name=$1 here=$PWD code
  [ "${COSET_ACTIVE-}" = "$project_name" ] || {
    _coset_log_error 'Active project state has drifted; run `coset status`'
    return 2
  }
  code=$(_coset_cli _shell deactivate --quiet) || return
  eval "$code" || return
  code=$(_coset_cli _shell activate "$project_name") || return
  eval "$code" || return
  [ "$PWD" = "$here" ] || [ ! -d "$here" ] || _coset_cd "$here"
  return 0
}

# Reload the active environment after `coset use`/`coset unuse` changed its module
# list. The cached modulefile still has the old dependency list, so unloading
# it first makes Lmod unload exactly what it loaded; then the file is
# regenerated and loaded again. A failed reload leaves the shell clean, as a
# failed activation does; the change itself is already saved.
_coset_reapply() {
  [ -n "${ZSH_VERSION-}" ] && emulate -L zsh
  local project_name=$1 module_name=$2 module_path=$3
  local mamba_env=${4-} python_manager=${5:-micromamba}

  if ! _coset_is_function module; then
    _coset_log_error 'Lmod is unavailable; run `coset doctor`'
    return 2
  fi
  if [ "${COSET_ACTIVE-}" != "$project_name" ]; then
    _coset_log_error 'Active project state has drifted; run `coset status`'
    return 2
  fi
  if ! module unload "$module_name"; then
    _coset_log_error 'Lmod project unload failed'
    return 2
  fi
  _coset_restore_login_modules
  if ! _coset_cli _materialize "$project_name" || ! module load "$module_name"; then
    _coset_log_error \
      "Could not reload '$project_name'; the change is saved. Fix the problem, then run: coset activate $project_name"
    _coset_rollback_activation \
      "$project_name" "$module_name" "$module_path" "$mamba_env" "$python_manager"
    return 2
  fi
  _coset_log_ok "Project '$project_name' updated in this shell 🔄"
}

_coset_no_active() {
  _coset_log_info 'No project is active'
}

coset() {
  [ -n "${ZSH_VERSION-}" ] && emulate -L zsh
  local code
  case ${1-} in
    activate|deactivate|reload)
      code=$(_coset_cli _shell "$@") || return
      eval "$code"
      ;;
    info)
      # Any adapter or site profile may define _coset_render_info to draw the
      # metadata (it receives the name, then label/value pairs).
      if _coset_is_function _coset_render_info; then
        code=$(_coset_cli _info-code "${@:2}") || return
        eval "$code"
      else
        _coset_cli "$@"
      fi
      ;;
    use|unuse)
      # The CLI edits the metadata and, for the active environment, leaves a
      # snippet in this file for the shell to evaluate.
      local code_file use_status
      if code_file=$(mktemp "${TMPDIR:-/tmp}/coset-code.XXXXXX" 2>/dev/null); then
        export COSET_SHELL_CODE_FILE=$code_file
        _coset_cli "$@"
        use_status=$?
        unset COSET_SHELL_CODE_FILE
        code=
        [ -s "$code_file" ] && code=$(cat "$code_file")
        rm -f -- "$code_file"
      else
        _coset_cli "$@"
        use_status=$?
      fi
      if [ "$use_status" -eq 0 ] && [ -n "$code" ]; then
        eval "$code"
        return
      fi
      return "$use_status"
      ;;
    '') _coset_cli --help ;;
    *) _coset_cli "$@" ;;
  esac
}
