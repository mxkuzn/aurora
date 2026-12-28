if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "ϟ  VENOM  ·  sudo  /  %u  ❯ "
    set -g fish_color_command bcfa3f --bold
    set -g fish_color_param edf4d8
    set -g fish_color_quote bcfa3f
    set -g fish_color_autosuggestion 8e957f
    set -g fish_color_error ff6b8b
    set -g fish_color_cwd bcfa3f
    set -g fish_color_operator bcfa3f
    set -g fish_color_redirection ff6b8b
    set -g fish_pager_color_prefix bcfa3f --bold
    set -gx BAT_THEME gruvbox-dark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#edf4d8,bg:#0c100a,hl:#bcfa3f,fg+:#e5f5bf,bg+:#242c1c,hl+:#ccf871,info:#bcfa3f,prompt:#ff6b8b,pointer:#ff6b8b,border:#7ea630'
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
            set_color brmagenta; echo 'ϟ V E N O M ϟ'; set_color normal
        end
    end
end
