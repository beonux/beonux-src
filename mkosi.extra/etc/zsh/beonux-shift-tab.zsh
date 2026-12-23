# Beonux Shift+Tab inline terminal command suggestions (non-destructive).
# Normal Tab completion remains untouched; nothing executes until Enter is pressed.

beonux_shift_tab_suggest() {
    emulate -L zsh
    local suggestions
    if ! command -v beonux-assist >/dev/null 2>&1; then
        zle -M "beonux-assist not found"
        return 0
    fi
    suggestions="$(beonux-assist suggest "${BUFFER}" 2>/dev/null)"
    if [[ -n "$suggestions" ]]; then
        zle -M $'Beonux suggestions (press Enter to run a command, Tab for normal completion):\n'"$suggestions"
    else
        zle -M "No suggestions for current buffer."
    fi
    zle -R
}

if [[ -n "${ZSH_VERSION:-}" ]] && zle -N beonux_shift_tab_suggest 2>/dev/null; then
    bindkey '^[[Z' beonux_shift_tab_suggest
fi
