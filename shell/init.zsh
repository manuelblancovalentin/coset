# Interactive Zsh integration for coset. Safe to source repeatedly.
[[ -n ${__COSET_INITIALIZED-} ]] && return 0
# A shell that already loaded the integration of the tool's former name (proj)
# keeps it: two integrations in one shell would fight over the prompt, the
# completion and the active-environment state. Open a new shell to use coset.
if [[ -n ${__PROJ_INITIALIZED-} ]]; then
  [[ -o interactive ]] && print -u2 -r -- 'coset: the former proj integration is loaded in this shell; open a new shell to use coset'
  return 0
fi
typeset -g __COSET_INITIALIZED=1

typeset -g COSET_TOOL_ROOT=${${(%):-%N}:A:h:h}
typeset -g COSET_SHELL_NAME=zsh

typeset -g COSET_COMPLETION_DIR=$COSET_TOOL_ROOT/shell/completions
if [[ ${fpath[(Ie)$COSET_COMPLETION_DIR]} -eq 0 ]]; then
  fpath=("$COSET_COMPLETION_DIR" $fpath)
fi

_coset_is_function() {
  (( $+functions[$1] ))
}

_coset_cd() {
  builtin cd -q -- "$1"
}

source "$COSET_TOOL_ROOT/shell/core.sh"

# Draw `coset info` as a dots panel, or as the CLI's plain table without dots.
# A site profile sourced later may redefine this function.
_coset_render_info() {
  emulate -L zsh
  local environment_name=$1
  shift
  if (( ! $+functions[panel_begin] || ! $+functions[panel_row] )); then
    local -i width=5 index
    for (( index = 1; index < $#; index += 2 )); do
      (( ${#argv[index]} > width )) && width=${#argv[index]}
    done
    print -r -- "Project environment: $environment_name"
    printf "%-${width}s  %s\n" FIELD VALUE "${(l:width::-:):-}" -----
    printf "%-${width}s  %s\n" "$@"
    return 0
  fi
  panel_begin
  panel_title "Project Environment · $environment_name"
  local label value styled_label styled_value
  while (( $# >= 2 )); do
    label=$1
    value=$2
    shift 2
    dots_style_string "$CLR_CYAN$CLR_BOLD" "$label"
    styled_label=$REPLY
    dots_style_string "$CLR_YELLOW" "$value"
    styled_value=$REPLY
    panel_row "  $styled_label: $styled_value"
  done
  panel_end
}

# Announce presence in the dots welcome table, if dots is loaded. This is
# presentation-only: dots does not discover or manage coset. dots treats the
# description as an opaque, already-styled string, so coset colors the tool
# names it mentions (Lmod, micromamba) the same command color dots itself
# uses, when dots' palette is available.
if (( $+functions[dots_register_tool] )); then
  local -a _coset_info=()
  man -w coset >/dev/null 2>&1 && _coset_info+=('man coset')
  _coset_info+=('tldr coset')
  local _coset_lmod=Lmod _coset_mamba=micromamba
  if (( $+functions[dots_style_string] )); then
    dots_style_string "$CLR_CMD" 'Lmod'; _coset_lmod=$REPLY
    dots_style_string "$CLR_CMD" 'micromamba'; _coset_mamba=$REPLY
  fi
  dots_register_tool coset '🧭' \
    "Metadata-driven project environment manager ($_coset_lmod + $_coset_mamba)." \
    "${_coset_info[@]}"
  unset _coset_info _coset_lmod _coset_mamba
fi

# Prompt segment: "[coset:<name> <tokens>] " in front of PROMPT while an environment is
# active, nothing otherwise. A framework that draws the badge itself (dots,
# unless DOTS_PROMPT=never) is left to do so, and COSET_PROMPT=off disables this.
# COSET_PROMPT_SEGMENT holds the segment in prompt-escape form for prompts that
# place it themselves (they need prompt_subst).
typeset -g _coset_prompt_badge=''
_coset_prompt_update() {
  emulate -L zsh
  [[ -o interactive ]] || return 0
  local badge='' label
  if [[ -n ${COSET_ACTIVE-} ]]; then
    # The tokens are read from the environment now (see "Prompt tokens" in core.sh).
    _coset_prompt_tokens
    label=${COSET_ACTIVE}${_coset_prompt_text:+ $_coset_prompt_text}
    if [[ -n ${NO_COLOR-} ]]; then
      badge="[coset:${label}]"
    else
      badge="%F{134}[coset:%f%F{cyan}${label}%f%F{134}]%f"
    fi
  fi
  typeset -g COSET_PROMPT_SEGMENT=$badge
  case ${COSET_PROMPT:-auto} in off|never|0) return 0 ;; esac
  if (( $+functions[dots_prompt_apply] )) && [[ ${DOTS_PROMPT:-always} != (never|0) ]]; then
    return 0
  fi
  # Forget the badge this hook added earlier, then add the current one.
  [[ -n $_coset_prompt_badge && $PROMPT == "$_coset_prompt_badge "* ]] &&
    PROMPT=${PROMPT#"$_coset_prompt_badge "}
  _coset_prompt_badge=''
  if [[ -n $badge ]]; then
    PROMPT="$badge $PROMPT"
    _coset_prompt_badge=$badge
  fi
}

autoload -Uz add-zsh-hook
add-zsh-hook precmd _coset_setup_mamba_alias
add-zsh-hook precmd _coset_prompt_update

source "$COSET_TOOL_ROOT/shell/completion.zsh"
