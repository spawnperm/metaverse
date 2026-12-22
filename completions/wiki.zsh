# Zsh completion для wiki-core CLI
#compdef wiki-index wiki-search wiki-retro wiki-health

_wiki_index() {
    _arguments \
        '--index-path[путь к индексу]:file:_files' \
        '--help[показать справку]' \
        '*:wiki_root:_files -/'
}

_wiki_search() {
    _arguments \
        '--top[count результатов]:number:' \
        '--index-path[путь к индексу]:file:_files' \
        '--json[JSON вывод]' \
        '--help[показать справку]' \
        '*:query:'
}

_wiki_retro() {
    _arguments \
        '--save-report[сохранить отчёт]:file:_files' \
        '--quiet[только exit code]' \
        '--help[показать справку]' \
        '*:solutions_dir:_files -/'
}

_wiki_health() {
    _arguments \
        '--wiki-root[корень wiki]:dir:_files -/' \
        '--configs[каталог конфигов]:dir:_files -/' \
        '--json[JSON вывод]' \
        '--help[показать справку]'
}

_wiki_index "$@"
_wiki_search "$@"
_wiki_retro "$@"
_wiki_health "$@"
