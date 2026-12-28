if status is-interactive
    set -gx EDITOR nano
    set -gx SUDO_PROMPT "✦  PULSAR  ·  sudo  /  %u  ❯ "
    set -g fish_color_command ff709b --bold
    set -g fish_color_param e9eaff
    set -g fish_color_quote ff709b
    set -g fish_color_autosuggestion c67ca9
    set -g fish_color_error ff6775
    set -g fish_color_cwd ff709b
    set -g fish_color_operator ff709b
    set -g fish_color_redirection ff6775
    set -g fish_pager_color_prefix ff709b --bold
    set -gx BAT_THEME Dracula
    set -gx FZF_DEFAULT_OPTS '--height=60% --reverse --border=sharp --color=fg:#ebe0f7,bg:#0b0f24,hl:#ff709b,fg+:#e9eaff,bg+:#262c53,hl+:#eecde7,info:#ff709b,prompt:#ff6775,pointer:#ff6775,border:#b67fad'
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
            set_color brmagenta; echo '✦ P U L S A R ✦'; set_color normal
        end
    end
end
