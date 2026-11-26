eval "$(starship init zsh)"

plugins=(git vi-mode direnv)

source $HOME/.oh-my-zsh/oh-my-zsh.sh
source $HOME/.zsh_profile
if [ -f "$HOME/.zsh_tokens" ]; then source $HOME/.zsh_tokens; fi

export EDITOR="nvim"
export NOTES="$HOME/Documents/zet"
export SCRIPTS="$HOME/.dotfiles/scripts"
export ZSH_COMPDUMP="$HOME/.cache/zsh/zcompdump"
export DOTNET_ROOT=/usr/local/share/dotnet

export TREE_PATH="$HOME/Projects/Work"

# export PATH="$BUN_INSTALL/bin:$SCRIPTS:$HOME/.zen/zen:$HOME/.local/bin:$GOPATH/bin:$TREE_PATH/machado/bin:$HOME/.local/bin/lua-5.4.8/src:$PATH"
export PATH="$BUN_INSTALL/bin:$SCRIPTS:$HOME/.zen/zen:$HOME/.local/bin:$TREE_PATH/machado/bin:$PATH"


eval "$(~/.local/bin/mise activate zsh)"
source <(fzf --zsh)

if [[ "$(uname)" == "Linux" ]]; then
  export DOCKER_HOST=unix:///var/run/docker.sock


  autoload -Uz compinit && compinit


  if test -d "$HOME/.datagrip"; then
    export PATH="$PATH:$HOME/.datagrip/bin"
  fi

  if [[ "$USER" == "rick" ]]; then
    if [ -f '/home/rick/Downloads/google-cloud-sdk/path.zsh.inc' ]; then . '/home/rick/Downloads/google-cloud-sdk/path.zsh.inc'; fi
    if [ -f '/home/rick/Downloads/google-cloud-sdk/completion.zsh.inc' ]; then . '/home/rick/Downloads/google-cloud-sdk/completion.zsh.inc'; fi

    # Add deno completions to search path
    if [[ ":$FPATH:" != *":/home/rick/.zsh/completions:"* ]]; then export FPATH="/home/rick/.zsh/completions:$FPATH"; fi
  fi

  if [[ "$USER" == "rick-arvore" ]]; then
    # opencode
    export PATH="/home/rick-arvore/.opencode/bin:$PATH"
  fi


  export PATH="/home/rick/.bun/bin:$PATH"

elif [[ "$(uname)" == "Darwin" ]]; then
  # The next line updates PATH for the Google Cloud SDK.
  # if [ -f '/Users/ricardo/google-cloud-sdk/path.zsh.inc' ]; then . '/Users/ricardo/google-cloud-sdk/path.zsh.inc'; fi
  # The next line enables shell command completion for gcloud.
  # if [ -f '/Users/ricardo/google-cloud-sdk/completion.zsh.inc' ]; then . '/Users/ricardo/google-cloud-sdk/completion.zsh.inc'; fi

  # opam configuration
  [[ ! -r /Users/ricardo/.opam/opam-init/init.zsh ]] || source /Users/ricardo/.opam/opam-init/init.zsh  > /dev/null 2> /dev/null

  # pnpm
  export PNPM_HOME="/Users/ricardo/Library/pnpm"
  case ":$PATH:" in
    *":$PNPM_HOME:"*) ;;
    *) export PATH="$PNPM_HOME:$PATH" ;;
  esac
  # pnpm end

  # initialise completions with ZSH's compinit
  autoload -Uz compinit && compinit

  # Added by Antigravity
  export PATH="/Users/ricardo/.antigravity/antigravity/bin:$PATH"
  
  # opencode
  export PATH=/home/rick/.opencode/bin:$PATH
fi

[ -f "$HOME/ai-scripts/shell/cpath.zsh" ] && source "$HOME/ai-scripts/shell/cpath.zsh"



# opencode
export PATH=/home/rick/.opencode/bin:$PATH

# bun completions
[ -s "/home/rick/.bun/_bun" ] && source "/home/rick/.bun/_bun"

# >>> Codex installer >>>
export PATH="/home/rick-arvore/.local/bin:$PATH"
# <<< Codex installer <<<

# kimi-code
export PATH="/home/rick-arvore/.kimi-code/bin:$PATH"
