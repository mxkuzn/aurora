if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "✦  VESPER  ·  sudo  /  %u  ❯ "
    set -g fish_color_command e6a65c --bold
    set -g fish_color_param f4e1cc
    set -g fish_color_quote efbb72
    set -g fish_color_autosuggestion ad8979
    set -g fish_color_error fb4854
    set -g fish_color_cwd e6a65c
    set -g fish_color_operator efbb72
    set -g fish_color_redirection ff6978
    set -g fish_pager_color_prefix efbb72 --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#f7dec6,bg:#130b0c,hl:#efbb72,fg+:#fff2d6,bg+:#531d21,hl+:#ffd686,info:#e6a65c,prompt:#fb4854,pointer:#fb4854,border:#b5764d'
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
            set_color brmagenta; echo '✦ V E S P E R ✦'; set_color normal
        end
    end
end
