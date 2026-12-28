if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "✦  TAIGA  ·  sudo  /  %u  ❯ "
    set -g fish_color_command 9adbd2 --bold
    set -g fish_color_param d7e9ed
    set -g fish_color_quote 9adbd2
    set -g fish_color_autosuggestion 8abbbd
    set -g fish_color_error ff8176
    set -g fish_color_cwd 9adbd2
    set -g fish_color_operator 9adbd2
    set -g fish_color_redirection ff8176
    set -g fish_pager_color_prefix 9adbd2 --bold
    set -gx BAT_THEME TwoDark
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#d2e8eb,bg:#0a1219,hl:#9adbd2,fg+:#d7e9ed,bg+:#223741,hl+:#c8e6e7,info:#9adbd2,prompt:#ff8176,pointer:#ff8176,border:#86b3b7'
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
            set_color brcyan; echo '✦ T A I G A ✦'; set_color normal
        end
    end
end
