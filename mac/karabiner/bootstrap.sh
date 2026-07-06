#!/usr/bin/env bash

set -euo pipefail

dotfiles_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo $dotfiles_dir

mkdir -p "${HOME}/.config/karabiner"
mkdir -p "${HOME}/.config/karabiner/assets"
rm -rf "${HOME}/.config/karabiner/assets/complex_modifications"

ln -s \
  "${dotfiles_dir}/assets/complex_modifications" \
  "${HOME}/.config/karabiner/assets/complex_modifications"

echo '✓ Karabiner complex modifications linked.'
