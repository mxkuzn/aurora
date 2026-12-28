if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "◊  ONYX  ·  sudo  /  %u  ❯ "
    set -g fish_color_command ff456a --bold
    set -g fish_color_param ededf8
    set -g fish_color_quote ff456a
    set -g fish_color_autosuggestion 8d8792
    set -g fish_color_error ff5675
    set -g fish_color_cwd ff456a
    set -g fish_color_operator ff456a
    set -g fish_color_redirection ff5675
    set -g fish_pager_color_prefix ff456a --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#ededf8,bg:#09080d,hl:#ff456a,fg+:#f0d1e0,bg+:#24161f,hl+:#f97c98,info:#ff456a,prompt:#ff5675,pointer:#ff5675,border:#a5314b'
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
            set_color brmagenta; echo '◊ O N Y X ◊'; set_color normal
        end
    end
end
