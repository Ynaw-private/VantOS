#!/usr/bin/env bash
# Regenera vanta-payload.tar.zst a partir del sistema actual.
# No incluye datos personales de navegación (cookies, historial, contraseñas)
# ni nada de ~/.config/opencode.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d /tmp/opencode/vanta-payload.XXXXXX)"
trap 'rm -rf "$TMP"' EXIT

HOME_SRC="${HOME}"
mkdir -p "$TMP/home" "$TMP/root"

# --- dotfiles del rice -----------------------------------------------------
for d in \
    .config/hypr \
    .config/waybar \
    .config/kitty \
    .config/fish \
    .config/fontconfig \
    .config/gtk-3.0 \
    .config/gtk-4.0 \
    .config/swayosd \
    .config/btop \
    .config/vanta \
    .config/xsettingsd \
    .config/wofi \
    .config/qt6ct \
    .config/qBittorrent/vanta-black \
    .local/bin \
    .local/share/applications \
    .local/share/icons \
    .local/share/color-schemes \
    .local/share/vanta \
    .local/share/floorp-extensions \
    Pictures/Wallpapers
do
    if [[ -e "$HOME_SRC/$d" ]]; then
        mkdir -p "$TMP/home/$(dirname "$d")"
        cp -a "$HOME_SRC/$d" "$TMP/home/$d"
    fi
done

for f in .config/Trolltech.conf .config/fastfetch/config.jsonc .config/mimeapps.list .config/welcome.conf .config/qBittorrent/qBittorrent.conf; do
    [[ -f "$HOME_SRC/$f" ]] || continue
    mkdir -p "$TMP/home/$(dirname "$f")"
    cp -a "$HOME_SRC/$f" "$TMP/home/$f"
done

# Quitar __pycache__ y datos de sesión de los scripts
find "$TMP/home/.local/bin" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true

# --- Floorp: página Home, perfil base y extensiones (sin datos personales) --
mkdir -p "$TMP/home/.config/floorp"
cp -a "$HOME_SRC/.config/floorp/home" "$TMP/home/.config/floorp/"
for f in profiles.ini installs.ini; do
    [[ -f "$HOME_SRC/.config/floorp/$f" ]] && cp -a "$HOME_SRC/.config/floorp/$f" "$TMP/home/.config/floorp/"
done

PROFILE="$(grep -m1 '^Path=' "$HOME_SRC/.config/floorp/profiles.ini" 2>/dev/null | cut -d= -f2- | tr -d '\r' || true)"
PROFILE="${PROFILE:-zob2oyi8.default-default}"
P_SRC="$HOME_SRC/.config/floorp/$PROFILE"
P_DST="$TMP/home/.config/floorp/$PROFILE"
if [[ -d "$P_SRC" ]]; then
    mkdir -p "$P_DST"
    for f in \
        user.js prefs.js extensions.json extension-preferences.json \
        extension-settings.json addons.json \
        container-prefs.json containers.json handlers.json \
        floorp-workspace-container-bindings.json
    do
        [[ -f "$P_SRC/$f" ]] && cp -a "$P_SRC/$f" "$P_DST/"
    done
    for d in extensions chrome floorp-os browser-extension-data extension-store-userscripts; do
        [[ -d "$P_SRC/$d" ]] && cp -a "$P_SRC/$d" "$P_DST/"
    done
fi

# --- Archivos de sistema ---------------------------------------------------
mkdir -p "$TMP/root/usr/share/sddm/themes" \
         "$TMP/root/etc/sddm.conf.d" \
         "$TMP/root/usr/local/libexec" \
         "$TMP/root/etc/systemd/system" \
         "$TMP/root/etc" \
         "$TMP/root/etc/xdg/qt6ct/colors" \
         "$TMP/root/usr/lib/floorp/distribution"

[[ -d /usr/share/sddm/themes/vanta ]] && cp -a /usr/share/sddm/themes/vanta "$TMP/root/usr/share/sddm/themes/"
[[ -f /etc/sddm.conf.d/10-vanta.conf ]] && cp -a /etc/sddm.conf.d/10-vanta.conf "$TMP/root/etc/sddm.conf.d/"
[[ -f /usr/local/libexec/tdp-set ]] && cp -a /usr/local/libexec/tdp-set "$TMP/root/usr/local/libexec/"
[[ -f /etc/systemd/system/tdp.service ]] && cp -a /etc/systemd/system/tdp.service "$TMP/root/etc/systemd/system/"
[[ -f /etc/systemd/system/vanta-cpu-performance.service ]] && cp -a /etc/systemd/system/vanta-cpu-performance.service "$TMP/root/etc/systemd/system/"
[[ -f /etc/tdp.conf ]] && cp -a /etc/tdp.conf "$TMP/root/etc/"
[[ -f /etc/tdp-defaults.conf ]] && cp -a /etc/tdp-defaults.conf "$TMP/root/etc/"

# Tema Vanta Black global para apps Qt (incluye la instancia root de rpi-imager)
if [[ -f "$HOME_SRC/.config/qt6ct/qt6ct.conf" ]]; then
    sed "s|color_scheme_path=.*|color_scheme_path=/etc/xdg/qt6ct/colors/VantaBlack.conf|" \
        "$HOME_SRC/.config/qt6ct/qt6ct.conf" > "$TMP/root/etc/xdg/qt6ct/qt6ct.conf"
fi
[[ -f "$HOME_SRC/.config/qt6ct/colors/VantaBlack.conf" ]] && cp -a "$HOME_SRC/.config/qt6ct/colors/VantaBlack.conf" "$TMP/root/etc/xdg/qt6ct/colors/"

mkdir -p "$TMP/root/usr/lib/floorp/distribution"
cat > "$TMP/root/usr/lib/floorp/distribution/policies.json" <<'EOF'
{
  "policies": {
    "DisableAppUpdate": true
  }
}
EOF

tar --zstd -cf "$HERE/vanta-payload.tar.zst" -C "$TMP" home root
printf 'Payload generado: %s (%s)\n' "$HERE/vanta-payload.tar.zst" "$(du -h "$HERE/vanta-payload.tar.zst" | cut -f1)"
