# AGENTS.md — VantOS

Repositorio del instalador de **VantOS**: convierte una instalación limpia de
**EndeavourOS con Hyprland** en el rice completo Vanta Black (Waybar, Hyprland,
Kitty, Fish, Floorp con Home/extensiones, tema SDDM, TDP, GRUB oculto, etc.).

## Estructura

| Archivo | Rol |
|---|---|
| `install.sh` | Único punto de entrada. Pide root **una sola vez**, instala paquetes oficiales y AUR, descarga/despliega el payload y aplica ajustes del sistema. |
| `vanta-payload.tar.zst` | Payload comprimido con dos raíces: `home/` (relativo a `$HOME`) y `root/` (relativo a `/`). |
| `build-payload.sh` | Regenera el payload desde una máquina VantOS ya configurada. |
| `gen-qbittorrent-theme.py` | Genera los iconos SVG monocromos del tema Vanta Black de qBittorrent. |
| `patch-rpi-imager.py` | Parchea `Style.qml` (recurso zstd en `qrc:`) de una copia local de `rpi-imager` con la paleta Vanta Dark y limpia `.qmlc`. También vive en `~/.local/share/vanta/patch-rpi-imager.py` (mantener sincronizadas ambas copias). |
| `README.md` | Uso para el usuario final. |
| `AGENTS.md` | Este archivo: reglas y contexto para agentes/contribuidores. |

## Reglas innegociables

1. **Una sola petición de contraseña root**: `sudo -v` al inicio + keepalive en
   segundo plano; cada operación privilegiada usa `sudo -n`. Nunca añadir
   llamadas `sudo` sin `-n` fuera del bloque inicial.
2. **No instalar ni empaquetar `opencode`**: no aparece en `OFFICIAL`, `AUR` ni
   en el payload. Tampoco copiar `~/.config/opencode`.
3. **Sin datos personales en el payload**: excluir cookies, historial,
   contraseñas y sesiones de navegadores; solo prefs, `user.js`, extensiones y
   la página Home de Floorp.
4. **Rutas portables**: el payload puede contener `/home/naw` literal;
   `install.sh` lo sustituye por el `$HOME` real en archivos de texto tras
   extraer. No introducir nuevas rutas absolutas a `/home/naw` sin pasar por esa
   sustitución.
5. **Idempotencia**: ejecutar el instalador dos veces no debe duplicar líneas en
   `/etc/pacman.conf`, `/etc/default/grub` ni romper servicios.
6. **Detección de hardware**: los paquetes Intel (`intel-ucode`,
   `intel-media-driver`, `libva-intel-driver`, `vulkan-intel`) y `tdp.service`
   se activan solo si el equipo expone ese hardware/RAPL.
7. **Instalación en un comando**: `install.sh` debe funcionar tanto localmente
   como por `curl -fsSL <raw>/install.sh | bash`, descargando el payload desde
   `PAYLOAD_URL` si no está junto al script. Sin dependencias extras además de
   `bash`, `tar --zstd`, `curl`/`wget`, `sudo` y `python3` (presentes en EOS).
8. **Idioma y estilo**: mensajes y comentarios en español; estética monocroma
   Vanta; sin prompts interactivos de `pacman`/`yay` (`--needed --noconfirm`).
9. **Sincronización obligatoria**: TODO cambio al rice, al payload o al
   instalador se refleja también en `AGENTS.md`, `README.md` cuando aplique, y
   se sube a GitHub (`Ynaw-private/VantOS`, rama `main`) antes de terminar.
10. **Apps con tema Vanta Black**: qBittorrent usa
    `~/.config/qBittorrent/vanta-black/` (`config.json`, `stylesheet.qss`,
    `icons/` generados por `gen-qbittorrent-theme.py`) y `qBittorrent.conf`
    con `UseCustomUITheme=true`, `Style=Fusion`, `ColorScheme=Dark`.
    Raspberry Pi Imager usa el wrapper `~/.local/bin/rpi-imager` con tema
    **Vanta Dark** (fondo `#0d0d0d`, acentos `#e0e0e0`) y **Wayland nativo**:
    quita `DISPLAY`/`XAUTHORITY` y fuerza `QT_QPA_PLATFORM=wayland` para que
    el hijo root elevado por `pkexec` abra ventana Wayland (`xwayland: 0`).
    **No usar `xhost`** ni depender de qt6ct para rpi-imager: `Style.qml` trae
    colores fijos y Qt lo carga desde el frame zstd de `qrc:` del binario;
    `patch-rpi-imager.py` reescribe ese frame (cabecera BE32 de tamaño en
    `offset-4`, relleno con ceros sin mover offsets) en
    `~/.local/lib/vanta/rpi-imager-bin`, parchea QML auxiliares/AOT y borra
    `~/.cache/Raspberry Pi/Raspberry Pi Imager/qmlcache/*.qmlc`. El wrapper
    regenera el binario solo si falta o si `/usr/bin/rpi-imager` es más nuevo;
    `install.sh` además lo pre-parchea tras instalar. No tocar la extensión
    `vanta-dark` de Floorp («Vanta Dark» del usuario es de rpi-imager).
    **No instalar `transmission-gtk`**: el cliente BitTorrent es
    `qbittorrent-enhanced` (AUR).
11. **Pantalla de bloqueo/suspensión**: `~/.config/hypr/hyprlock.conf` y
    `~/.config/hypr/hypridle.conf` replican el login SDDM Vanta Black (mismo
    fondo `/usr/share/sddm/themes/vanta/background.png`, tipografía
    JetBrainsMono y paleta monocroma). `hypridle` arranca desde `hyprland.lua`.
    **No probar `hyprlock` matándolo con SIGTERM**: deja el bloqueo de sesión
    atascado en Hyprland y obliga a reiniciar el compositor.
12. **Selector de wallpapers (`SUPER + SHIFT + W`)**: `~/.local/bin/wallpaper-menu`
    es un daemon GTK3 + GtkLayerShell residente (`wallpaper-menu --daemon` en
    `hyprland.lua`, socket `$XDG_RUNTIME_DIR/vanta-wallpaper-menu-$UID.sock`).
    Muestra una **preview grande** 16:9 (`fit_mode=cover`) y una tira de
    miniaturas con los archivos de `~/Pictures/Wallpapers` (recursivo). Flechas/
    Tab/rueda actualizan la preview y aplican en vivo; Enter o clic fijan y
    cierran; Esc, clic fuera o pérdida real de foco cierran. Se aplica con
    `hyprctl hyprpaper wallpaper "<monitor>,<ruta>"` (en **hyprpaper 0.8** el IPC
    es hyprwire: `hyprctl hyprpaper wallpaper` exige nombre de monitor real
    como `eDP-1`, NO `*`, y `.hyprpaper.sock` no acepta texto plano) y persiste
    `path =` en `~/.config/hypr/hyprpaper.conf`.
13. **Reloj de Waybar en 12 horas**: `clock` usa `format: "{:%I:%M %p}"` y
    `locale: "en_US.UTF-8"`. Waybar usa `fmt`/chrono: **`%-I` no existe** (da
    `chrono format error` y cae al formato por defecto 24h). Tras cambiar
    `config.jsonc` hay que **reiniciar `waybar`** (`kill -USR2` solo recarga CSS).
14. **Detalles GTK / herramientas en este equipo**:
    - **No está instalado `pycairo`**: usar `Gtk.Image` + `GdkPixbuf` pre-escalado
      (nada de `DrawingArea` con `cairo.Context`, que lanza `Couldn't find
      foreign struct converter`).
    - En layer-shell, `win.is_active()` puede ser `False` los primeros ~0,5 s
      tras `present_with_time` aunque la ventana ya tenga foco; comprobar
      `Gdk.WindowState.FOCUSED` y aplicar gracia ≥0,8 s antes de autocerrar.
    - Los menús GTK (`app-menu`, `tdp-menu`, `rice-settings`, `wallpaper-menu`)
      requieren `python-gobject`, `gtk3`, `gdk-pixbuf2` y `gtk-layer-shell` en
      `OFFICIAL` (ya incluidos).
    - Nunca matar scripts con `pkill -f <patrón>` si la propia línea de shell
      contiene el patrón (mata al shell con exit 143); buscar `argv` exacto en
      `/proc` o usar `pkill -x`.

## Flujo de trabajo

- Cambiar el rice en una máquina VantOS → `./build-payload.sh` → revisar
  `tar --zstd -tf vanta-payload.tar.zst` y buscar datos sensibles → commit.
- El payload debe permanecer por debajo del límite de 100 MB por archivo de
  GitHub (actualmente ~32 MB, zstd).
- Antes de commit: `bash -n install.sh build-payload.sh` y extraer el payload en
  un directorio temporal para comprobar que no incluye `opencode` ni secretos.

## Instalación pública

```sh
curl -fsSL https://raw.githubusercontent.com/Ynaw-private/VantOS/main/install.sh | bash
```

Repositorio: `Ynaw-private/VantOS` (público). El comando pide la contraseña de
root una única vez, deja GRUB oculto con `GRUB_DISTRIBUTOR='VantOS'`, instala el
tema SDDM `vanta` y requiere reinicio para aplicar el login.
