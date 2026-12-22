[ -x "$HOME/.local/bin/mise" ] && eval "$("$HOME/.local/bin/mise" activate zsh)"

export EDITOR="nvim"
export NOTES="$HOME/Documents/zet"
export SCRIPTS="$HOME/.dotfiles/scripts"
export TREE_PATH="$HOME/Projects/Work"

# prompt and plugins (oh-my-zsh runs compinit)
export ZSH_COMPDUMP="$HOME/.cache/zsh/zcompdump"
mkdir -p "${ZSH_COMPDUMP:h}"
[ -d "$HOME/.zsh/completions" ] && fpath=("$HOME/.zsh/completions" $fpath)
plugins=(git vi-mode direnv)
source "$HOME/.oh-my-zsh/oh-my-zsh.sh"
eval "$(starship init zsh)"

# aliases, functions, keybinds
source "$HOME/.zsh_profile"
source "$HOME/.config/zsh/cpath.zsh"
source <(fzf --zsh)

# secrets: lives only on this machine, never in the repo
[ -f "$HOME/.zsh_tokens" ] && source "$HOME/.zsh_tokens"

if [[ "$(uname)" == "Linux" ]]; then
  export DOCKER_HOST=unix:///var/run/docker.sock
elif [[ "$(uname)" == "Darwin" ]]; then
  export DOTNET_ROOT=/usr/local/share/dotnet
  export PNPM_HOME="$HOME/Library/pnpm"
  [ -r "$HOME/.opam/opam-init/init.zsh" ] && source "$HOME/.opam/opam-init/init.zsh" &>/dev/null
fi

for sdk in path completion; do
  [ -f "$HOME/Downloads/google-cloud-sdk/$sdk.zsh.inc" ] && source "$HOME/Downloads/google-cloud-sdk/$sdk.zsh.inc"
done
unset sdk
[ -s "$HOME/.bun/_bun" ] && source "$HOME/.bun/_bun"
[ -f "$HOME/.deno/env" ] && source "$HOME/.deno/env"

# PATH: a new tool gets one line here. (N) skips folders this machine does not have.
typeset -U path
path=(
  $HOME/.deno/bin(N)
  $HOME/.opencode/bin(N)
  $HOME/.kimi-code/bin(N)
  $HOME/.local/bin
  $HOME/.bun/bin(N)
  $HOME/.antigravity/antigravity/bin(N)
  $HOME/Library/pnpm(N)
  $path
  $HOME/.zen/zen(N)
  $TREE_PATH/machado/bin(N)
  $SCRIPTS
)
export PATH
