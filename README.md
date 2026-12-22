# My dotfiles

"We're all in this together" - Troy Bolton

Each folder is a [stow](https://www.gnu.org/software/stow/) package: what is inside mirrors `$HOME`.

```sh
git clone git@github.com:ricardoraposo/.dotfiles.git ~/.dotfiles
~/.dotfiles/setup-fedora.sh   # new Fedora machine (setup-mac.sh on a Mac)
~/.dotfiles/link.sh           # only the links; run it again after adding a file
~/.dotfiles/link.sh -n        # dry run
```

## Packages

| Where | Packages |
| --- | --- |
| Everywhere | `zsh` `bash` `git` `tmux` `vim` `nvim` `kitty` `ghostty` `starship` `mise` `opencode` `herdr` `fonts` |
| Linux | `sway` `waybar` `kanshi` `audio` `camlight` `apps` |
| Mac | `aerospace` `yabai` |
| Not linked | `i3` (old, before sway) |

- `audio`: moves the sound to the Bluetooth headset when it connects, and back to the laptop when it leaves.
- `camlight`: panel for the webcam exposure, on `Super+C`. `camlight --preset tarde` applies a preset without the panel, and a service reapplies the last one when the camera connects. Tests: `cd ~/.local/share/camlight && python3 -m unittest discover -s tests -t .`
- `apps`: launchers and updaters in `~/.local/bin`, with their menu entries.
- `scripts` and `wallpapers` are not packages: `scripts` is on the `PATH`, and sway reads `wallpapers` from here.

## Rules

- This repo is public. Tokens go in `~/.zsh_tokens`, which stays on the machine.
- `opencode` and `herdr` write sessions and logins next to their config. `link.sh` links them file by file, so that state stays in `$HOME`.
- `fonts` holds only open source fonts. Paid ones go straight to `~/.local/share/fonts`, outside the repo.
- A new tool that needs the `PATH` gets one line in the `path=( )` list of `zsh/.zshrc`. Installers like to append their own block at the end of the file: move it there.
- New package: create `name/.config/...`, add it to the list in `link.sh`, run `./link.sh name`.
