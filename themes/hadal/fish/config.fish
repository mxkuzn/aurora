if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "≈  HADAL  ·  sudo  /  %u  ❯ "
    set -g fish_color_command 3ce7db --bold
    set -g fish_color_param d7f7fa
    set -g fish_color_quote 3ce7db
    set -g fish_color_autosuggestion 77969f
    set -g fish_color_error ff778e
    set -g fish_color_cwd 3ce7db
    set -g fish_color_operator 3ce7db
    set -g fish_color_redirection ff778e
    set -g fish_pager_color_prefix 3ce7db --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#d7f7fa,bg:#040e18,hl:#3ce7db,fg+:#bdf4f5,bg+:#0b2b3b,hl+:#6eece5,info:#3ce7db,prompt:#ff778e,pointer:#ff778e,border:#289a99'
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
            set_color brmagenta; echo '≈ H A D A L ≈'; set_color normal
        end
    end
end
