if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "◆  MALACHITE  ·  sudo  /  %u  ❯ "
    set -g fish_color_command 60deab --bold
    set -g fish_color_param e1f6ed
    set -g fish_color_quote 60deab
    set -g fish_color_autosuggestion 7f988f
    set -g fish_color_error fb7970
    set -g fish_color_cwd 60deab
    set -g fish_color_operator 60deab
    set -g fish_color_redirection fb7970
    set -g fish_pager_color_prefix 60deab --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#e1f6ed,bg:#061410,hl:#60deab,fg+:#ccf2e2,bg+:#113127,hl+:#8ae6c0,info:#60deab,prompt:#fb7970,pointer:#fb7970,border:#409775'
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
            set_color brmagenta; echo '◆ M A L A C H I T E ◆'; set_color normal
        end
    end
end
