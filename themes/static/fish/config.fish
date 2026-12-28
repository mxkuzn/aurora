if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "/// STATIC  ·  sudo  /  %u  ❯ "
    set -g fish_color_command ce9aff --bold
    set -g fish_color_param f3e4fc
    set -g fish_color_quote f3c370
    set -g fish_color_autosuggestion 9677a7
    set -g fish_color_error ff4762
    set -g fish_color_cwd ce9aff
    set -g fish_color_operator f3c370
    set -g fish_color_redirection ff6476
    set -g fish_pager_color_prefix f3c370 --bold
    set -gx BAT_THEME Dracula
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#eadef5,bg:#100b15,hl:#f3c370,fg+:#fff2d6,bg+:#3f2051,hl+:#ffd686,info:#ce9aff,prompt:#ff4762,pointer:#ff4762,border:#9958ca'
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
            set_color brmagenta; echo '/// STATIC'; set_color normal
        end
    end
end
