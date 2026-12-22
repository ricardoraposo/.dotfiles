# cpath: copy the full path of a project (any git repo under ~/Projects) to the clipboard.
#
# Usage:
#   cpath <name>   exact folder name first, then fuzzy match on the folder name
#   cpath          pick a project with fzf
#   cpath .        copy the current directory
#
# Sourced from ~/.zshrc after compinit so the tab completion registers.

_project_dirs() {
  local project_dir
  fd -H -L --prune '^\.git$' ~/Projects -d 4 |
    sed 's|/\.git/\{0,1\}$||' |
    while read -r project_dir; do
      printf '%s\t%s\n' "${project_dir:t}" "$project_dir"
    done
}

cpath() {
  local dir
  if [[ $1 == . ]]; then
    dir=$PWD
  elif [[ -n $1 ]]; then
    dir=$(_project_dirs | awk -F'\t' -v name="$1" '$1 == name { print $2; exit }')
    [[ -z $dir ]] && dir=$(_project_dirs | fzf -f "$1" --nth=1 --delimiter=$'\t' | head -1 | cut -f2)
  else
    dir=$(_project_dirs |
      fzf --nth=1 --delimiter=$'\t' --margin 15% --border=rounded --color bg+:-1 \
        --preview 'ls -1 {2}' |
      cut -f2)
  fi
  if [[ -z $dir ]]; then
    [[ -n $1 ]] && echo "cpath: no project matches '$1'" >&2
    return 1
  fi
  if [[ -n $WAYLAND_DISPLAY ]] && command -v wl-copy >/dev/null; then
    printf '%s' "$dir" | wl-copy >/dev/null 2>&1
  elif command -v pbcopy >/dev/null; then
    printf '%s' "$dir" | pbcopy
  else
    printf '%s' "$dir" | xclip -selection clipboard >/dev/null 2>&1
  fi
  echo "copied $dir"
}

_cpath() { compadd -- ${(f)"$(_project_dirs | cut -f1)"} }
(( $+functions[compdef] )) && compdef _cpath cpath
