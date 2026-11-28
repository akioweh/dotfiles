managed with [chezmoi](https://chezmoi.io)

Stuff here are the "relatively trivial" dotfiles.
More complicated configuration have their own repos out-of-tree:

- [editor (nvim)](https://github.com/akioweh/nvim)
- [keyboard (zmk)](https://github.com/akioweh/k2-zmk-config)
- [llm harness (pi)](https://github.com/akioweh/pi-config)

## Apply on a new machine

```sh
sh -c "$(curl -fsLS https://get.chezmoi.io)" -- init --apply akioweh/dotfiles
```
