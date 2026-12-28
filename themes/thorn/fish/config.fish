if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "♠  THORN  ·  sudo  /  %u  ❯ "
    set -g fish_color_command c096fa --bold
    set -g fish_color_param f1e8ff
    set -g fish_color_quote c096fa
    set -g fish_color_autosuggestion 8f859d
    set -g fish_color_error ff607f
    set -g fish_color_cwd c096fa
    set -g fish_color_operator c096fa
    set -g fish_color_redirection ff607f
    set -g fish_pager_color_prefix c096fa --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#f1e8ff,bg:#0b0810,hl:#c096fa,fg+:#e9dafe,bg+:#231732,hl+:#d0b1fc,info:#c096fa,prompt:#ff607f,pointer:#ff607f,border:#8062a8'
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
            set_color brmagenta; echo '♠ T H O R N ♠'; set_color normal
        end
    end
end
