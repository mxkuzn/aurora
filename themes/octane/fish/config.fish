if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "»  OCTANE  ·  sudo  /  %u  ❯ "
    set -g fish_color_command ff493d --bold
    set -g fish_color_param f4f1ea
    set -g fish_color_quote ff493d
    set -g fish_color_autosuggestion 939290
    set -g fish_color_error ff5449
    set -g fish_color_cwd ff493d
    set -g fish_color_operator ff493d
    set -g fish_color_redirection ff5449
    set -g fish_pager_color_prefix ff493d --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#f4f1ea,bg:#0d0e11,hl:#ff493d,fg+:#f6d5cd,bg+:#28272a,hl+:#fb8075,info:#ff493d,prompt:#ff5449,pointer:#ff5449,border:#a73b35'
    alias ll='eza -lah --icons=auto --group-directories-first'
    alias tree='eza --tree --level=2 --icons=auto --group-directories-first'
    alias ff='fastfetch'
    zoxide init fish | source
    fzf --fish | source
    starship init fish | source
    function fish_greeting
        if test "$TERM" = foot -a "$COLUMNS" -ge 78 -a "$LINES" -ge 16
            fastfetch
        else
            set_color brmagenta; echo '» O C T A N E »'; set_color normal
        end
    end
end
