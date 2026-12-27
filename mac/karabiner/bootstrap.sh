#!/usr/bin/env bash

set -euo pipefail
if ! command -v python3 >/dev/null 2>&1; then
  echo 'Python 3 is required to sync active Karabiner rules.' >&2
  exit 1
fi

dotfiles_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "$dotfiles_dir"

mkdir -p "${HOME}/.config/karabiner"
mkdir -p "${HOME}/.config/karabiner/assets"

complex_modifications_source="${dotfiles_dir}/assets/complex_modifications"
complex_modifications_target="${HOME}/.config/karabiner/assets/complex_modifications"

if [[ -L "${complex_modifications_target}" ]]; then
  rm "${complex_modifications_target}"
elif [[ -e "${complex_modifications_target}" ]]; then
  echo "Refusing to replace existing non-symlink: ${complex_modifications_target}" >&2
  exit 1
fi

ln -s "${complex_modifications_source}" "${complex_modifications_target}"
echo '✓ Karabiner complex modifications linked.'

karabiner_config="${HOME}/.config/karabiner/karabiner.json"
if [[ -f "${karabiner_config}" ]]; then
  python3 "${dotfiles_dir}/sync-complex-modifications.py" \
    "${complex_modifications_source}" \
    "${karabiner_config}"
else
  echo "Karabiner profile not found; skipping active-rule sync."
fi
