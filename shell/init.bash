# Interactive Bash integration for coset. Safe to source repeatedly.
[ -n "${__COSET_INITIALIZED-}" ] && return 0
# A shell that already loaded the integration of the tool's former name (proj)
# keeps it: two integrations in one shell would fight over the prompt, the
# completion and the active-environment state. Open a new shell to use coset.
if [ -n "${__PROJ_INITIALIZED-}" ]; then
  case $- in *i*) printf 'coset: the former proj integration is loaded in this shell; open a new shell to use coset\n' >&2 ;; esac
  return 0
fi
__COSET_INITIALIZED=1

__coset_source=${BASH_SOURCE[0]}
# Resolving a symlink needs readlink; the usual direct source starts nothing.
[ -L "$__coset_source" ] && __coset_source=$(readlink -f -- "$__coset_source")
case $__coset_source in
  /*) ;;
  *) __coset_source=$PWD/$__coset_source ;;
esac
__coset_source=${__coset_source%/*}
COSET_TOOL_ROOT=${__coset_source%/*}
COSET_SHELL_NAME=bash
unset __coset_source

_coset_is_function() {
  declare -F "$1" >/dev/null
}

_coset_cd() {
  builtin cd -- "$1" >/dev/null
}

. "$COSET_TOOL_ROOT/shell/core.sh"
. "$COSET_TOOL_ROOT/shell/completions/coset.bash"

# Defer the mamba alias to the first prompt, after micromamba's hook.
# PROMPT_COMMAND is an array from Bash 5.1 on, and may still be a string.
case "$(declare -p PROMPT_COMMAND 2>/dev/null)" in
  "declare -a"*)
    [[ " ${PROMPT_COMMAND[*]} " == *" _coset_setup_mamba_alias "* ]] ||
      PROMPT_COMMAND=(_coset_setup_mamba_alias "${PROMPT_COMMAND[@]}")
    ;;
  *)
    case ";${PROMPT_COMMAND-};" in
      *";_coset_setup_mamba_alias;"*) ;;
      *) PROMPT_COMMAND="_coset_setup_mamba_alias${PROMPT_COMMAND:+;$PROMPT_COMMAND}" ;;
    esac
    ;;
esac

# Prompt segment: "[coset:<name> <tokens>] " while an environment is active,
# nothing otherwise (see "Prompt tokens" in core.sh). The hook only maintains COSET_PROMPT_SEGMENT (no subprocess) and,
# unless the prompt already mentions it, puts a reference to it in front of PS1.
# A prompt that wants the segment elsewhere includes ${COSET_PROMPT_SEGMENT}
# itself; COSET_PROMPT=off leaves PS1 alone. \001 and \002 are readline's
# "non-printing" markers, the form that survives parameter expansion.
_coset_prompt_update() {
  local name=${COSET_ACTIVE-}
  if [ -z "$name" ]; then
    COSET_PROMPT_SEGMENT=
  else
    # The tokens (a Python or wolf environment active in this shell, ...) are
    # read from the environment now, so they follow what the person does here.
    _coset_prompt_tokens
    name=$name${_coset_prompt_text:+ $_coset_prompt_text}
    if [ -n "${NO_COLOR-}" ]; then
      COSET_PROMPT_SEGMENT="[coset:$name]"
    else
      COSET_PROMPT_SEGMENT=$'\001\e[38;5;134m\002[coset:\001\e[36m\002'$name$'\001\e[38;5;134m\002]\001\e[0m\002'
    fi
  fi
  case ${COSET_PROMPT-auto} in off|never|0) return 0 ;; esac
  case ${PS1-} in
    ''|*COSET_PROMPT_SEGMENT*) ;;
    *) shopt -q promptvars && PS1='${COSET_PROMPT_SEGMENT:+$COSET_PROMPT_SEGMENT }'$PS1 ;;
  esac
  return 0
}

case "$(declare -p PROMPT_COMMAND 2>/dev/null)" in
  "declare -a"*)
    [[ " ${PROMPT_COMMAND[*]} " == *" _coset_prompt_update "* ]] ||
      PROMPT_COMMAND+=(_coset_prompt_update)
    ;;
  *)
    case ";${PROMPT_COMMAND-};" in
      *";_coset_prompt_update;"*) ;;
      *) PROMPT_COMMAND="${PROMPT_COMMAND:+${PROMPT_COMMAND%;};}_coset_prompt_update" ;;
    esac
    ;;
esac
