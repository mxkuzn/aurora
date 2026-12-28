if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "▰  COBALT  ·  sudo  /  %u  ❯ "
    set -g fish_color_command 729dff --bold
    set -g fish_color_param f1f4ff
    set -g fish_color_quote 729dff
    set -g fish_color_autosuggestion 8893b1
    set -g fish_color_error ff805d
    set -g fish_color_cwd 729dff
    set -g fish_color_operator 729dff
    set -g fish_color_redirection ff805d
    set -g fish_pager_color_prefix 729dff --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#f1f4ff,bg:#070e27,hl:#729dff,fg+:#dce6ff,bg+:#13275c,hl+:#9bb9ff,info:#729dff,prompt:#ff805d,pointer:#ff805d,border:#4b6dbc'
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
            set_color brmagenta; echo '▰ C O B A L T ▰'; set_color normal
        end
    end
end
