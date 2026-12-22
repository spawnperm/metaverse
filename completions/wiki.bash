# Bash completion для wiki-core CLI
# Установка: source completions/wiki.bash или добавь в ~/.bashrc

_wiki_index() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    opts="--index-path --help"
    
    case "${prev}" in
        --index-path)
            COMPREPLY=( $(compgen -f -- "${cur}") )
            return 0
            ;;
    esac
    
    COMPREPLY=( $(compgen -W "${opts}" -- "${cur}") )
    return 0
}

_wiki_search() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    opts="--top --index-path --json --help"
    
    case "${prev}" in
        --top|--index-path)
            COMPREPLY=( $(compgen -f -- "${cur}") )
            return 0
            ;;
    esac
    
    COMPREPLY=( $(compgen -W "${opts}" -- "${cur}") )
    return 0
}

_wiki_retro() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    opts="--save-report --quiet --help"
    
    case "${prev}" in
        --save-report)
            COMPREPLY=( $(compgen -f -- "${cur}") )
            return 0
            ;;
    esac
    
    COMPREPLY=( $(compgen -W "${opts}" -- "${cur}") )
    return 0
}

_wiki_health() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    opts="--wiki-root --configs --json --help"
    
    case "${prev}" in
        --wiki-root|--configs)
            COMPREPLY=( $(compgen -d -- "${cur}") )
            return 0
            ;;
    esac
    
    COMPREPLY=( $(compgen -W "${opts}" -- "${cur}") )
    return 0
}

complete -F _wiki_index wiki-index
complete -F _wiki_search wiki-search
complete -F _wiki_retro wiki-retro
complete -F _wiki_health wiki-health
