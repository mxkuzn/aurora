if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "◇  SIROCCO  ·  sudo  /  %u  ❯ "
    set -g fish_color_command ff804a --bold
    set -g fish_color_param f7edef
    set -g fish_color_quote ff804a
    set -g fish_color_autosuggestion 9b8a8c
    set -g fish_color_error ff6b5d
    set -g fish_color_cwd ff804a
    set -g fish_color_operator ff804a
    set -g fish_color_redirection ff6b5d
    set -g fish_pager_color_prefix ff804a --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#f7edef,bg:#150d11,hl:#ff804a,fg+:#f8dbd4,bg+:#361b1d,hl+:#fca380,info:#ff804a,prompt:#ff6b5d,pointer:#ff6b5d,border:#ad5738'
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
            set_color brmagenta; echo '◇ S I R O C C O ◇'; set_color normal
        end
    end
end
