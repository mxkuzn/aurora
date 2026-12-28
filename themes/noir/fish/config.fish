if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "◈  NOIR  ·  sudo  /  %u  ❯ "
    set -g fish_color_command f7f7f2 --bold
    set -g fish_color_param dadbdd
    set -g fish_color_quote f7f7f2
    set -g fish_color_autosuggestion 848688
    set -g fish_color_error e3e3e4
    set -g fish_color_cwd f7f7f2
    set -g fish_color_operator f7f7f2
    set -g fish_color_redirection e3e3e4
    set -g fish_pager_color_prefix f7f7f2 --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#dadbdd,bg:#090a0b,hl:#f7f7f2,fg+:#dfe0e0,bg+:#27292c,hl+:#eeeeeb,info:#f7f7f2,prompt:#e3e3e4,pointer:#e3e3e4,border:#a2a3a1'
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
            set_color brmagenta; echo '◈ N O I R ◈'; set_color normal
        end
    end
end
