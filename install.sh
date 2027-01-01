#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ "${XDG_SESSION_TYPE:-x11}" = wayland ]; then
  echo "NaconDesk se ha probado para X11, no Wayland." >&2; exit 1
fi
for tool in antimicrox python3 xdotool wpctl onboard dbus-send flock pgrep; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Falta $tool. Instálalo antes de continuar." >&2; exit 1
  fi
done
mkdir -p "$HOME/.local/bin" "$HOME/.config/nacondesk" "$HOME/.local/share/applications" "$HOME/.local/state"
# Evita pisar una instalación anterior.
for dest in "$HOME/.local/bin/nacondesk" "$HOME/.local/bin/nacondesk-helper.py" "$HOME/.config/nacondesk/profile.amgp"; do
  if [ -e "$dest" ]; then echo "Ya existe $dest. Sin cambios." >&2; exit 1; fi
done
cp "$ROOT/bin/nacondesk" "$HOME/.local/bin/nacondesk"
chmod +x "$HOME/.local/bin/nacondesk"
python3 - "$ROOT" "$HOME" <<'PYCODE'
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
root,home=map(Path,sys.argv[1:])
for src,dest in [
 (root/'src/nacondesk-helper.py',home/'.local/bin/nacondesk-helper.py'),
 (root/'profiles/nacondesk.amgp.template',home/'.config/nacondesk/profile.amgp'),
]:
    dest.write_text(src.read_text().replace('__NACON_HOME__',str(home)))
for extra in (root/'src/extras').glob('*') if (root/'src/extras').is_dir() else []:
    dest=home/'.local/bin'/extra.name
    if dest.exists():
        print(f'Usando auxiliar existente: {dest}')
        continue
    dest.write_text(extra.read_text().replace('__NACON_HOME__',str(home)))
    dest.chmod(0o755)
PYCODE
cat > "$HOME/.local/share/applications/nacondesk.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=NaconDesk
Comment=Control de escritorio con mando Xbox/Nacon
Exec=$HOME/.local/bin/nacondesk
Terminal=false
Categories=Utility;
EOF
echo "NaconDesk instalado. Ejecútalo con: $HOME/.local/bin/nacondesk"
echo "Tu instalación original no se ha modificado. Evita ejecutar ambas a la vez."
