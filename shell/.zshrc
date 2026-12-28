# Aurora interactive profile. Only loaded by aurora-shell.
[[ -o interactive ]] || return
typeset -g AU_ROOT=$ZDOTDIR AU_BASE=$HOME/.local/share/aurora-local
typeset +x ZDOTDIR
export AU_ATUIN=$(whence -p atuin)
[[ $AU_ATUIN == "$AU_ROOT/bin/atuin" ]] && AU_ATUIN=/usr/bin/atuin
typeset -g AU_STATE=${XDG_STATE_HOME:-$HOME/.local/state}/aurora-shell
typeset -g AU_CACHE=${XDG_CACHE_HOME:-$HOME/.cache}/aurora-shell
[[ -d $AU_STATE && -d $AU_CACHE ]] || (umask 077; mkdir -p -- "$AU_STATE" "$AU_CACHE")
export NVM_DIR="$HOME/.nvm" BUN_INSTALL="$HOME/.bun" PNPM_HOME="$HOME/.local/share/pnpm"
typeset -gU path fpath
path=("$AU_ROOT/bin" "$HOME/.local/bin" "$PNPM_HOME"
      "$BUN_INSTALL/bin" "$HOME/.cargo/bin" $path)
if [[ -z $NVM_BIN && -r $NVM_DIR/alias/default ]]; then
  _au_default=$(<"$NVM_DIR/alias/default")
  case $_au_default in
    node|stable) _nodes=("$NVM_DIR"/versions/node/v*/bin(N/nOn)) ;;
    system) _nodes=() ;;
    *)
      if [[ -x $NVM_DIR/versions/node/v${_au_default#v}/bin/node && $_au_default != *[^v0-9.]* ]]; then
        _nodes=("$NVM_DIR/versions/node/v${_au_default#v}/bin")
      else
        _nodes=()
        [[ -s $NVM_DIR/nvm.sh ]] && source "$NVM_DIR/nvm.sh"
      fi ;;
  esac
  (( $#_nodes )) && export NVM_BIN=$_nodes[1]
  unset _nodes _au_default
fi
if [[ -n $NVM_BIN && -x $NVM_BIN/node ]]; then
  path=("$AU_ROOT/bin" "$HOME/.local/bin" "$PNPM_HOME" "$BUN_INSTALL/bin" "$NVM_BIN" "$HOME/.cargo/bin" $path)
  export NVM_INC="${NVM_BIN:h}/include/node"
fi
# Load NVM on demand instead of scanning all Node installations at startup.
(( $+functions[nvm] )) || nvm() {
  [[ -s $NVM_DIR/nvm.sh ]] || { print -u2 'NVM is unavailable'; return 1; }
  unfunction nvm
  source "$NVM_DIR/nvm.sh" --no-use
  nvm "$@"
}
HISTFILE=$AU_STATE/history
HISTSIZE=30000
SAVEHIST=25000
setopt hist_ignore_space hist_ignore_all_dups hist_reduce_blanks hist_find_no_dups
setopt share_history extended_history hist_verify interactive_comments
setopt no_beep prompt_percent
unsetopt prompt_bang
zmodload zsh/datetime
zmodload zsh/terminfo
autoload -Uz compinit add-zsh-hook
_au_history_filter() {
  local line=${(L)1}
  [[ $line =~ '(password|passwd|secret|api[_-]?key|access[_-]?token|bearer)[ =:]' ]] && return 2
  return 0
}
add-zsh-hook zshaddhistory _au_history_filter

_au_dump="$AU_CACHE/compdump-$ZSH_VERSION"
if [[ -f $_au_dump && -O $_au_dump && $_au_dump -nt /usr/share/zsh/site-functions ]]; then
  compinit -C -d "$_au_dump"
else
  compinit -i -d "$_au_dump"
fi
unset _au_dump
bindkey -e
zstyle ':completion:*' matcher-list '' 'm:{a-zA-Z}={A-Za-z}'
zstyle ':completion:*' menu no
zstyle ':completion:*:descriptions' format '[%d]'
zstyle ':completion:*:git-checkout:*' sort false
zstyle ':fzf-tab:*' use-fzf-default-opts yes
zstyle ':fzf-tab:*' fzf-flags --bind=tab:accept --preview-window=right:45%:wrap
zstyle ':fzf-tab:complete:(cd|ls|ll|cat|bat|less|nvim|vim|nano|cp|mv):*' fzf-preview 'au-preview "$realpath"'
if [[ -r $HOME/.local/share/fzf-tab/fzf-tab.zsh ]]; then
  source "$HOME/.local/share/fzf-tab/fzf-tab.zsh"
else
  zstyle ":completion:*" menu select
fi
(( $+commands[zoxide] )) && eval "$(zoxide init zsh)"
source /usr/share/zsh/plugins/zsh-history-substring-search/zsh-history-substring-search.zsh
for _au_key in "$terminfo[kcuu1]" '^[[A' '^[OA'; do [[ -n $_au_key ]] && bindkey "$_au_key" history-substring-search-up; done
for _au_key in "$terminfo[kcud1]" '^[[B' '^[OB'; do [[ -n $_au_key ]] && bindkey "$_au_key" history-substring-search-down; done
unset _au_key
alias ll='eza -lah --icons=auto --group-directories-first'
alias tree='eza --tree --level=2 --icons=auto --group-directories-first'
alias ff=fastfetch lg=lazygit
alias grep='grep --color=auto' ls='ls --color=auto'

(( $+commands[delta] )) && export GIT_PAGER="${GIT_PAGER:-delta}" BAT_PAGER="less -FRX"
export STARSHIP_NUM_THREADS=2
source "$AU_ROOT/extra.zsh"
typeset -g AU_THEME='' AU_MODE='' AU_RICH='' AU_STARTED='' AU_STAR=''
typeset -gA ZSH_HIGHLIGHT_STYLES
_au_theme() {
  local name=$(<"$AU_BASE/current")
  local _k
  [[ -n $name && $name != *[^a-z]* && -f $AU_ROOT/themes/$name/palette.zsh ]] || name=thorn
  [[ $name != $AU_THEME ]] || return 0
  AU_THEME=$name
  source "$AU_ROOT/themes/$name/palette.zsh"
  export STARSHIP_CONFIG="$AU_ROOT/themes/$name/starship.toml"
  export FZF_DEFAULT_OPTS="--height=54% --layout=reverse --border=rounded --prompt='$au_mark  ' --pointer='›' --marker='◆' --color=fg:$au_fg,bg:$au_bg,hl:$au_a,fg+:$au_fg,bg+:$au_panel,hl+:$au_b,info:$au_sub,prompt:$au_a,pointer:$au_b,border:$au_line"
  ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE="fg=$au_sub"
  HISTORY_SUBSTRING_SEARCH_HIGHLIGHT_FOUND="bg=$au_panel,fg=$au_a,bold"
  HISTORY_SUBSTRING_SEARCH_HIGHLIGHT_NOT_FOUND="fg=$au_err,bold"
  for _k in command builtin function alias precommand; do ZSH_HIGHLIGHT_STYLES[$_k]="fg=$au_a,bold"; done
  ZSH_HIGHLIGHT_STYLES[unknown-token]="fg=$au_err,bold"
  ZSH_HIGHLIGHT_STYLES[commandseparator]="fg=$au_b,bold"
  ZSH_HIGHLIGHT_STYLES[single-quoted-argument]="fg=$au_b"
  ZSH_HIGHLIGHT_STYLES[double-quoted-argument]="fg=$au_b"
  ZSH_HIGHLIGHT_STYLES[comment]="fg=$au_sub"
  ZSH_HIGHLIGHT_STYLES[path]="fg=$au_fg,underline"
  [[ -n $TMUX && $TMUX == */aurora-local,* ]] && command tmux source-file "$AU_ROOT/themes/$name/tmux.conf" 2>/dev/null
  return 0
}
_au_mode() {
  local mode=eco
  [[ -f $AU_STATE/mode ]] && mode=$(<"$AU_STATE/mode")
  if [[ $mode != full || ! -x $AU_ATUIN || $+commands[starship] == 0 ]]; then mode=eco; fi
  [[ $mode != $AU_MODE ]] || return 0
  AU_MODE=$mode
  if [[ $mode == full ]]; then
    if [[ -z $AU_RICH ]]; then
      eval "$(starship init zsh --print-full-init)"
      AU_STAR=$PROMPT
      eval "$(atuin init zsh --disable-up-arrow --disable-ctrl-r)"
      AU_RICH=1
      ZSH_AUTOSUGGEST_STRATEGY=(history)
    fi
    add-zsh-hook preexec prompt_starship_preexec
    add-zsh-hook precmd prompt_starship_precmd
    add-zsh-hook preexec _atuin_preexec
    add-zsh-hook precmd _atuin_precmd
    add-zsh-hook zshaddhistory _atuin_zshaddhistory
    # Keep the mode switch last so the exiting command has a complete history record.
    if (( ${precmd_functions[(I)_au_prompt]} )); then
      add-zsh-hook -d precmd _au_prompt
      add-zsh-hook precmd _au_prompt
    fi
    bindkey '^R' atuin-search
    PROMPT=$AU_STAR
    setopt promptsubst
  else
    add-zsh-hook -d preexec prompt_starship_preexec
    add-zsh-hook -d precmd prompt_starship_precmd
    add-zsh-hook -d preexec _atuin_preexec
    add-zsh-hook -d precmd _atuin_precmd
    add-zsh-hook -d zshaddhistory _atuin_zshaddhistory
    bindkey '^R' au-history
    unsetopt promptsubst
  fi
  RPROMPT=''
  PROMPT2='%F{8}·· %f'
  return 0
}
shell-mode() {
  case "$1" in
    eco|full)
      if [[ $1 == full && ( ! -x $AU_ATUIN || $+commands[starship] == 0 ) ]]; then
        print -u2 'Install Atuin and Starship to use Full mode.'
        return 1
      fi
      (umask 077; print -r -- "$1" >| "$AU_STATE/mode.$$" && mv -f -- "$AU_STATE/mode.$$" "$AU_STATE/mode") || return 1
      print -r -- "Aurora · $1  /  applies at the next prompt" ;;
    '') print -r -- "$au_title  /  $AU_MODE" ;;
    *) print -u2 'Usage: shell-mode [eco|full]'; return 2 ;;
  esac
}
compdef '_arguments "1:mode:(eco full)"' shell-mode
_au_before() { AU_STARTED=$EPOCHSECONDS; }
_au_prompt() {
  local rc=$? elapsed=0
  if [[ -n $AU_STARTED ]]; then
    elapsed=$((EPOCHSECONDS-AU_STARTED))
    AU_STARTED=''
    if [[ $AU_MODE == full && $elapsed -ge 30 && -n $WAYLAND_DISPLAY ]]; then
      (command notify-send -a 'Aurora Shell' -t 5000 "Command finished · ${elapsed}s" "Exit status $rc" >/dev/null 2>&1 &!)
    fi
  fi
  _au_theme
  _au_mode
  if [[ $AU_MODE == eco ]]; then
    RPROMPT="%F{$au_sub}eco%f"
    PROMPT="%F{$au_a}%B$au_mark%b%f %F{$au_fg}%3~%f %(?.%F{$au_a}$au_arrow.%F{$au_err}×%?)%f "
  else
    RPROMPT="%F{$au_sub}${(U)au_title}  %F{$au_b}$au_mark%f"
  fi
  return 0
}
_au_theme
_au_mode
add-zsh-hook preexec _au_before
add-zsh-hook precmd _au_prompt
ZSH_AUTOSUGGEST_STRATEGY=(history)
# All editing plugins are registered before the first prompt. Bind once per shell.
ZSH_AUTOSUGGEST_MANUAL_REBIND=1
ZSH_AUTOSUGGEST_BUFFER_MAX_SIZE=120
ZSH_AUTOSUGGEST_HISTORY_IGNORE=' *'
source /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh
unset ZSH_AUTOSUGGEST_USE_ASYNC
source /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
