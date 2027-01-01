#!/usr/bin/env bash
set -euo pipefail
# No borra scripts auxiliares que puedan pertenecer a otras herramientas.
rm -f "$HOME/.local/bin/nacondesk" "$HOME/.local/bin/nacondesk-helper.py" "$HOME/.local/share/applications/nacondesk.desktop"
echo "Lanzador y controlador NaconDesk retirados. Perfil y auxiliares conservados en el equipo."
