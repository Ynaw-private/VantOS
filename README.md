# VantOS — instalador completo (base EndeavourOS + Hyprland)

## Contenido
- `install.sh`: instalador principal. Pide la contraseña de root **una sola vez** al empezar y usa `sudo -n` + keepalive para el resto.
- `vanta-payload.tar.zst`: configuración actual (Hyprland, Waybar, Kitty, Fish, GTK, Floorp Home + extensiones, scripts de `~/.local/bin`, override de apps, iconos Vanta, wallpapers, tema SDDM, servicios TDP/performance).
- `build-payload.sh`: regenera el payload desde este equipo si cambias algo del rice.

## Uso
En una instalación limpia de EndeavourOS con Hyprland, como usuario normal:

```sh
cd vanta-installer
./install.sh
```

También funciona en un solo comando desde GitHub:

```sh
curl -fsSL https://raw.githubusercontent.com/Ynaw-private/VantOS/main/install.sh | bash
```

Después, **reinicia** para entrar en VantOS (login Vanta Black) con todos los servicios activos.

## Notas
- **No instala `opencode`** ni copia `~/.config/opencode`.
- Cliente BitTorrent: **`qbittorrent-enhanced`** (AUR) con tema Vanta Black
  monocromo y `@import` de iconos SVG propios; **no se instala Transmission**.
- **Raspberry Pi Imager** se lanza vía `~/.local/bin/rpi-imager` con tema
  Vanta Black (qt6ct + Material Dark) y `xorg-xhost` para su elevación root en
  Wayland.
- La suspensión/bloqueo (`hyprlock` + `hypridle`) usa el mismo fondo, fuente y
  paleta que la pantalla de inicio de sesión Vanta Black.
- El payload **no incluye datos personales** del navegador (cookies, historial, contraseñas); solo `user.js`, prefs, extensiones y la página Home.
- Las rutas `/home/naw` se adaptan automáticamente a tu `$HOME`.
- Los paquetes específicos de Intel (`intel-ucode`, drivers VA-API/Vulkan) y `tdp.service` solo se activan si el hardware los expone.
