#!/usr/bin/env bash
# Links the packages into $HOME. Run it again after you add a file or a package.
#   ./link.sh            every package for this system
#   ./link.sh nvim zsh   only these
#   ./link.sh -n         dry run
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

common=(zsh bash git tmux vim nvim kitty ghostty starship mise opencode herdr fonts)
linux=(sway waybar kanshi audio camlight apps)
mac=(aerospace yabai)

# apps that write state next to their config: link file by file, so the state stays out of the repo
unfolded=" opencode herdr "

flags=()
if [[ "${1:-}" == "-n" ]]; then flags+=(-n -v); shift; fi

packages=("$@")
if [[ ${#packages[@]} -eq 0 ]]; then
  packages=("${common[@]}")
  if [[ "$(uname)" == "Darwin" ]]; then packages+=("${mac[@]}"); else packages+=("${linux[@]}"); fi
fi

# these must be real folders, or stow would link the whole folder into the repo
mkdir -p ~/.config/{zsh,git,systemd/user,wireplumber/wireplumber.conf.d} \
  ~/.local/bin ~/.local/share/{fonts,applications,claude-desktop-rpm}

for package in "${packages[@]}"; do
  extra=()
  [[ "$unfolded" == *" $package "* ]] && extra+=(--no-folding)
  stow -t "$HOME" -R ${flags[@]+"${flags[@]}"} ${extra[@]+"${extra[@]}"} "$package"
done
