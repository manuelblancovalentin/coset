# Register immediately when compinit already ran. Otherwise the completion file
# on fpath is discovered when the user's later compinit runs.
autoload -Uz _coset
(( $+functions[compdef] )) && compdef _coset coset
return 0
