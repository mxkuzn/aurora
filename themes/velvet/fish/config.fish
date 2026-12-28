if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "◎  VELVET  ·  sudo  /  %u  ❯ "
    set -g fish_color_command ff8db6 --bold
    set -g fish_color_param fce4ee
    set -g fish_color_quote ff8db6
    set -g fish_color_autosuggestion a28696
    set -g fish_color_error ff708b
    set -g fish_color_cwd ff8db6
    set -g fish_color_operator ff8db6
    set -g fish_color_redirection ff708b
    set -g fish_pager_color_prefix ff8db6 --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#fce4ee,bg:#190e1b,hl:#ff8db6,fg+:#fcd6e5,bg+:#401e35,hl+:#fea9c8,info:#ff8db6,prompt:#ff708b,pointer:#ff708b,border:#b16081'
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
            set_color brmagenta; echo '◎ V E L V E T ◎'; set_color normal
        end
    end
end
