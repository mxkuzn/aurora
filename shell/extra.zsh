au-history() {
  local line
  line=$(fc -rl -n 1 | fzf --no-sort --query="$LBUFFER" --header='History · Enter to edit') || return 0
  BUFFER=$line; CURSOR=$#BUFFER
  zle reset-prompt
}
zle -N au-history
_au_files() {
  local f
  f=$(fd -t f -t d -E node_modules -E target -E .git --print0 | fzf --read0 --preview='au-preview {}') || return 0
  LBUFFER+=${(q)f}
  zle reset-prompt
}
zle -N au-files _au_files
bindkey '^T' au-files
# Only pair characters at a token boundary. Leave pastes and shell quotes alone.
_au_pair() {
  local ch=$KEYS mate
  case "$ch" in
    '(') mate=')' ;; '[') mate=']' ;; '{') mate='}' ;;
    ')'|']'|'}') if [[ $RBUFFER[1] == $ch ]]; then (( ++CURSOR )); else LBUFFER+=$ch; fi; return 0 ;;
    *) mate=$ch ;;
  esac
  if [[ $RBUFFER[1] == $ch && $mate == $ch ]]; then
    (( ++CURSOR )); return 0
  fi
  if [[ ( -z $LBUFFER || $LBUFFER[-1] == [[:space:]=] ) && ( -z $RBUFFER || $RBUFFER[1] == [[:space:]] ) ]]; then
    RBUFFER="$mate$RBUFFER"
  fi
  LBUFFER+=$ch
}
zle -N au-pair _au_pair
for _au_c in '(' '[' '{' ')' ']' '}' '"' "'"; do bindkey "$_au_c" au-pair; done
unset _au_c
gb() {
  local ref
  ref=$(git for-each-ref --format='%(refname:short)' refs/heads | fzf --header='Switch branch' --preview='git log --color=always -8 --oneline {} --') || return
  [[ -n $ref ]] && git switch -- "$ref"
}
procs() {
  local line pid
  line=$(ps -u "$UID" -o pid=,pcpu=,rss=,comm= --sort=-pcpu | fzf --header='PID    CPU    KiB    COMMAND     /     Enter for details') || return
  pid=${${=line}[1]}
  [[ $pid == <-> && $pid != $$ && $pid -gt 1 ]] || return 1
  ps -p "$pid" -o pid,etime,pcpu,rss,comm || return
  if read -q "reply?Send TERM to PID $pid? [y/N] "; then print; kill -TERM "$pid"; else print; fi
}
shell-help() {
  local choice
  choice=$(command fzf --delimiter='  +' --header="$au_mark  $au_title · $AU_MODE  /  Enter to copy into the prompt" < "$AU_ROOT/commands.txt") || return
  [[ -n $choice ]] && print -z -- "${choice%%  *}"
}
alias ah=shell-help
shell-keys() {
  print -P "%F{$au_a}%B$au_mark  $au_title  /  $AU_MODE%b%f"
  print -r -- 'Tab           Complete, filter and preview
Right         Accept a history suggestion at the end of the line
Up / Down     Search history by substring
Ctrl+R        Search history, select to edit
Ctrl+T        Insert a file or directory
ah            Find a command or change mode
Space prefix  Skip a command in interactive history'
}
