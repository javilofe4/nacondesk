# NaconDesk

Control ligero del escritorio Linux mediante un mando **Nacon Pro Compact for Xbox**.
Basado en **AntiMicroX + Python**, probado por su autor en **Xubuntu con X11**.
Proyecto comunitario no afiliado a Nacon ni Microsoft.

## Funciones

- Ratón y accesos rápidos configurados mediante un perfil AntiMicroX.
- Cruceta como flechas; acceso al teclado virtual Onboard (L3).
- Volumen mediante el stick derecho, compatible con PipeWire (`wpctl`).
- Captura de pantalla mediante botón Xbox si está configurado en la versión local del controlador.
- La asignación exacta de botones depende del perfil incluido y puede variar con sus modificaciones.

## Requisitos

X11, Python 3 (biblioteca estándar), AntiMicroX, `xdotool`, `wpctl` (PipeWire), `onboard`, `dbus-send`, `flock`, `pgrep`.
La configuración está orientada al mando Nacon Pro Compact: la compatibilidad con otros mandos **no está verificada**.

## Instalación

```bash
sudo apt install antimicrox xdotool onboard python3 dbus-bin procps util-linux wireplumber
# wpctl es parte de WirePlumber; necesita una configuración de audio compatible.
./install.sh
~/.local/bin/nacondesk
```

La instalación crea un lanzador **NaconDesk** independiente. No modifica los perfiles ni el lanzador de AntiMicroX usados previamente. Evita ejecutar ambos controladores al mismo tiempo.

## Cómo funciona

- `src/nacondesk-helper.py`: lectura directa de eventos del joystick y atajos.
- `profiles/nacondesk.amgp.template`: perfil AntiMicroX. El instalador adapta `__NACON_HOME__` al HOME del usuario.
- `bin/nacondesk`: arranca AntiMicroX y mantiene el controlador auxiliar activo.
- `src/extras/`: scripts auxiliares referenciados por el perfil, si los hay.
- `reference/`: wrapper original conservado para trazabilidad, **no necesario para instalar**.

## Limitaciones

Primera publicación experimental, **sin pruebas en otros equipos**. El perfil proviene de una configuración personal adaptada para distribuirla. Algunas combinaciones dependen de la versión de AntiMicroX, de los atajos del entorno de escritorio y de los extras presentes.

## Desarrollo

`python3 -m py_compile src/nacondesk-helper.py` valida la sintaxis de la versión capturada.

## Licencia

MIT. Véase [LICENSE](LICENSE).
