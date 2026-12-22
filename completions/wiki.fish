# Fish completion для wiki-core CLI
# Установка: source completions/wiki.fish или cp в ~/.config/fish/completions/

complete -c wiki-index -l index-path -r -d "Путь к индексу"
complete -c wiki-index -l help -d "Справка"

complete -c wiki-search -l top -x -d "Число результатов"
complete -c wiki-search -l index-path -r -d "Путь к индексу"
complete -c wiki-search -l json -d "JSON-вывод"
complete -c wiki-search -l help -d "Справка"

complete -c wiki-retro -l save-report -r -d "Сохранить отчёт"
complete -c wiki-retro -l quiet -d "Тихий режим"
complete -c wiki-retro -l help -d "Справка"

complete -c wiki-health -l wiki-root -r -d "Корень wiki"
complete -c wiki-health -l configs -r -d "Каталог конфигов"
complete -c wiki-health -l json -d "JSON-вывод"
complete -c wiki-health -l help -d "Справка"

complete -c wiki-agents -f -a "list" -d "Подкоманды"
complete -c wiki-agents -l json -d "JSON-вывод"
complete -c wiki-agents -l help -d "Справка"

complete -c wiki-import -l agent -x -a "pi dsh opencode hermes all" -d "Агент"
complete -c wiki-import -l help -d "Справка"

complete -c assistant-agent -l help -d "Справка"
