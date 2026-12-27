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
    Raspberry Pi Imager usa el wrapper `~/.local/bin/rpi-imager` (qt6ct +
    Material Dark) y `xhost +SI:localuser:root` en el arranque de Hyprland
    para que su auto-elevación pkexec pueda dibujar en XWayland bajo Wayland;
    el tema Qt global de root vive en `/etc/xdg/qt6ct/`.
    **No instalar `transmission-gtk`**: el cliente BitTorrent es
    `qbittorrent-enhanced` (AUR).
11. **Pantalla de bloqueo/suspensión**: `~/.config/hypr/hyprlock.conf` y
    `~/.config/hypr/hypridle.conf` replican el login SDDM Vanta Black (mismo
    fondo `/usr/share/sddm/themes/vanta/background.png`, tipografía
    JetBrainsMono y paleta monocroma). `hypridle` arranca desde `hyprland.lua`.
    **No probar `hyprlock` matándolo con SIGTERM**: deja el bloqueo de sesión
    atascado en Hyprland y obliga a reiniciar el compositor.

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
