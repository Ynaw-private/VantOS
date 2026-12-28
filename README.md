# VantOS — instalador completo (base EndeavourOS + Hyprland)

## Contenido
- `install.sh`: instalador principal. Pide la contraseña de root **una sola vez** al empezar y usa `sudo -n` + keepalive para el resto.
- `vanta-payload.tar.zst`: configuración actual (Hyprland, Waybar, Kitty, Fish, GTK, Floorp Home + extensiones, scripts de `~/.local/bin`, override de apps, iconos Vanta, wallpapers, tema SDDM, servicios TDP/performance).
- `build-payload.sh`: regenera el payload desde este equipo si cambias algo del rice.
- `patch-rpi-imager.py`: aplica el tema Vanta Dark a Raspberry Pi Imager (copia local parcheada en `~/.local/lib/vanta/`).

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
- **Raspberry Pi Imager** se lanza vía `~/.local/bin/rpi-imager` en Wayland nativo
  (sin `DISPLAY` ni `XAUTHORITY`, por lo que su elevación `pkexec` abre ventana
  Wayland sin `xhost`) y con **tema Vanta Dark** monocromo parcheado en `Style.qml`
  de su `qrc:` por `patch-rpi-imager.py` (el wrapper regenera el parche solo si
  falta o tras actualizar el paquete).
- **Reloj de Waybar en 12 horas**: formato `h:mm AM/PM` (`{:%I:%M %p}` con locale
  `en_US.UTF-8`) y calendario en el tooltip.
- **Selector de wallpapers con preview (`SUPER + SHIFT + W`)**: pequeño menú
  Vanta residente con preview grande 16:9 y miniaturas de `~/Pictures/Wallpapers`
  (incluidas subcarpetas como `VantOS/`). Las flechas, Tab o la rueda alternan la
  preview y previsualizan el fondo en vivo; `Enter` o clic fijan y cierran; `Esc`
  o clic fuera cierran. El cambio se aplica al momento y queda guardado en
  `~/.config/hypr/hyprpaper.conf`.
- La suspensión/bloqueo (`hyprlock` + `hypridle`) usa el mismo fondo, fuente y
  paleta que la pantalla de inicio de sesión Vanta Black.
- El payload **no incluye datos personales** del navegador (cookies, historial, contraseñas); solo `user.js`, prefs, extensiones y la página Home.
- Las rutas `/home/naw` se adaptan automáticamente a tu `$HOME`.
- Los paquetes específicos de Intel (`intel-ucode`, drivers VA-API/Vulkan) y `tdp.service` solo se activan si el hardware los expone.
