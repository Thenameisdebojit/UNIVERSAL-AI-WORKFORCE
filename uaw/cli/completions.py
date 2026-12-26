"""Static shell completion scripts. They never inspect component files."""

SCRIPTS = {
    "powershell": r'''Register-ArgumentCompleter -Native -CommandName uaw -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)
    $commands = @('search','info','list','stats','verify','doctor','install','plan','locate','uninstall','history','orphans','recover','updates','update-info','update-plan','update','update-status','backups','backup-info','rollback','update-history','update-recover','config','init','browse','completions','orchestrator','security','compatibility','policy')
    $commands | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object { [System.Management.Automation.CompletionResult]::new($_, $_, 'Command', $_) }
}''',
    "bash": r'''_uaw_complete() {
  local cur="${COMP_WORDS[COMP_CWORD]}"
  local commands="search info list stats verify doctor install plan locate uninstall history orphans recover updates update-info update-plan update update-status backups backup-info rollback update-history update-recover config init browse completions orchestrator security compatibility policy"
  COMPREPLY=( $(compgen -W "$commands --help --json --confirm --all --scope --platform --category --status --search --tree --explain --include-optional" -- "$cur") )
}
complete -F _uaw_complete uaw''',
    "zsh": r'''#compdef uaw
_arguments '1:command:(search info list stats verify doctor install plan locate uninstall history orphans recover updates update-info update-plan update update-status backups backup-info rollback update-history update-recover config init browse completions orchestrator security compatibility policy)' '*:argument:->args'
case $words[2] in
  install|update|rollback|uninstall) _arguments '--confirm[authorize operation]' '--json[emit JSON]' '--scope=[installation scope]' '--platform=[target platform]' ;;
  list|updates) _arguments '--all[include all statuses]' '--scope=[installation scope]' '--platform=[target platform]' '--category=[component category]' '--json[emit JSON]' ;;
  orchestrator) _arguments '1:subcommand:(plan agents status)' ;;
esac'''
}
