# Beonux Rust-first interactive shell environment & modern CLI aliases
export EDITOR="hx"
export VISUAL="hx"
export TERMINAL="kitty"

case "$-" in
    *i*)
        command -v eza >/dev/null 2>&1 && alias ls='eza --icons=auto' ll='eza -la --icons=auto' la='eza -a --icons=auto' lt='eza --tree --icons=auto'
        command -v bat >/dev/null 2>&1 && alias cat='bat --paging=never'
        command -v rg >/dev/null 2>&1 && alias grep='rg'
        command -v fd >/dev/null 2>&1 && alias find='fd'
        command -v dust >/dev/null 2>&1 && alias du='dust'
        command -v duf >/dev/null 2>&1 && alias df='duf'
        command -v procs >/dev/null 2>&1 && alias ps='procs'
        command -v btop >/dev/null 2>&1 && alias top='btop'
        command -v btm >/dev/null 2>&1 && alias htop='btm'
        command -v gping >/dev/null 2>&1 && alias ping='gping'
        command -v doggo >/dev/null 2>&1 && alias dig='doggo'
        command -v xh >/dev/null 2>&1 && alias http='xh'
        command -v difft >/dev/null 2>&1 && alias diff='difft'
        command -v trash-put >/dev/null 2>&1 && alias rm='trash-put'
        command -v nvim >/dev/null 2>&1 && alias vim='nvim' vi='nvim'
        command -v yazi >/dev/null 2>&1 && alias fm='yazi'
        command -v lazygit >/dev/null 2>&1 && alias lg='lazygit'
        command -v lazydocker >/dev/null 2>&1 && alias ld='lazydocker'
        command -v tldr >/dev/null 2>&1 && alias help='tldr'

        if [ -n "${BASH_VERSION:-}" ]; then
            command -v mise >/dev/null 2>&1 && eval "$(mise activate bash)"
            command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init bash)"
            command -v atuin >/dev/null 2>&1 && eval "$(atuin init bash)"
            command -v starship >/dev/null 2>&1 && eval "$(starship init bash)"
        elif [ -n "${ZSH_VERSION:-}" ]; then
            command -v mise >/dev/null 2>&1 && eval "$(mise activate zsh)"
            command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init zsh)"
            command -v atuin >/dev/null 2>&1 && eval "$(atuin init zsh)"
            command -v starship >/dev/null 2>&1 && eval "$(starship init zsh)"
        fi
        ;;
esac
