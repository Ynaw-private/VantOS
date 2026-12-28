#!/usr/bin/env bash
# =============================================================================
# VantOS — instalador completo (base EndeavourOS + Hyprland)
#
# Uso (desde una instalación limpia de EndeavourOS con Hyprland, como usuario
# normal), en un solo comando:
#
#     curl -fsSL https://raw.githubusercontent.com/Ynaw-private/VantOS/main/install.sh | bash
#
# O localmente, dentro de la carpeta con install.sh y vanta-payload.tar.zst:
#
#     ./install.sh
#
# Pide la contraseña de root UNA SOLA VEZ al principio; el resto se ejecuta
# sin preguntar nada. NO instala opencode ni copia su configuración.
# =============================================================================
set -euo pipefail
export LC_ALL=C

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_SLUG="${VANTOS_REPO:-Ynaw-private/VantOS}"
PAYLOAD_URL="https://raw.githubusercontent.com/${REPO_SLUG}/main/vanta-payload.tar.zst"
PAYLOAD="$HERE/vanta-payload.tar.zst"
TMP_PAYLOAD=''
USER_NAME="$(id -un)"
USER_HOME="$(eval echo ~"$USER_NAME")"

say() { printf '\033[1;37m==>\033[0m %s\n' "$*"; }
ok()  { printf '\033[1;32m OK\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m !!\033[0m %s\n' "$*" >&2; }

if [[ "$(id -u)" -eq 0 ]]; then
    echo "Ejecuta este script como usuario normal (no como root)." >&2
    exit 1
fi
command -v sudo >/dev/null || { echo "Falta sudo." >&2; exit 1; }

if [[ ! -f "$PAYLOAD" ]]; then
    say "Descargando configuración de VantOS desde GitHub..."
    TMP_PAYLOAD="$(mktemp /tmp/opencode/vantos-payload.XXXXXX.tar.zst)"
    if command -v curl >/dev/null; then
        curl -fL --retry 3 -o "$TMP_PAYLOAD" "$PAYLOAD_URL"
    else
        wget -q -O "$TMP_PAYLOAD" "$PAYLOAD_URL"
    fi
    PAYLOAD="$TMP_PAYLOAD"
fi

# ---------------------------------------------------------------------------
# 1) ÚNICA petición de contraseña + keepalive durante toda la instalación
# ---------------------------------------------------------------------------
say "Contraseña de root (una sola vez):"
sudo -v
KEEPALIVE_PID=''
(
    while kill -0 "$$" 2>/dev/null; do
        sudo -n -v 2>/dev/null || true
        sleep 45
    done
) &
KEEPALIVE_PID=$!
cleanup() {
    [[ -n "$KEEPALIVE_PID" ]] && kill "$KEEPALIVE_PID" 2>/dev/null || true
    [[ -n "$TMP_PAYLOAD" ]] && rm -f "$TMP_PAYLOAD"
    sudo -n -k 2>/dev/null || true
}
trap cleanup EXIT

# ---------------------------------------------------------------------------
# 2) Paquetes oficiales (excluyendo opencode y lo ya propio de EOS/base)
# ---------------------------------------------------------------------------
OFFICIAL=(
    alsa-plugins alsa-utils bluetui bluez bluez-utils brightnessctl btop
    cantarell-fonts cava cliphist direnv dmidecode dolphin duf ethtool
    ex-vi-compat eza fastfetch fish freetype2 fwupd geoclue gdk-pixbuf2 git glances
    gnome-desktop-4 gnome-keyring gpu-screen-recorder grim
    gst-libav gst-plugin-pipewire gst-plugin-va gst-plugins-ugly
    gtk-layer-shell gtk3 gtkmm3
    haruna hdparm hypridle hyprland hyprlock hyprpaper hyprpicker hyprsunset
    impala inxi iwd jq kate kimageformats kio-fuse kitty
    libappindicator libdvdcss libgsf libopenraw modemmanager networkmanager
    networkmanager-openconnect networkmanager-openvpn nilfs-utils
    noto-fonts noto-fonts-cjk noto-fonts-emoji noto-fonts-extra okular
    openconnect openvpn pipewire-alsa pipewire-jack pipewire-pulse pkgfile
    playerctl plocate polkit-gnome poppler-glib power-profiles-daemon
    python-gobject python-jinja python-lz4 python-packaging qt5-base qt5-declarative
    qt5-graphicaleffects qt5-quickcontrols2 qt5-svg qt5-translations qt6-wayland
    rpi-imager rsync rtkit sddm slurp sof-firmware starship sudo swappy swayosd
    systemd-sysvcompat tldr trash-cli ttf-bitstream-vera
    ttf-dejavu ttf-jetbrains-mono-nerd ttf-liberation ttf-opensans unrar
    unzip usb_modeswitch vpnc waybar wget whois wireless-regdb wireplumber
    wl-clipboard wofi xdg-desktop-portal-hyprland xdg-user-dirs xdg-utils
    xl2tpd xsettingsd yay ydotool zoxide zstd
)

# Específicos de Intel (solo si el equipo los tiene)
if grep -qi 'GenuineIntel' /proc/cpuinfo; then
    OFFICIAL+=(intel-ucode)
fi
if lspci 2>/dev/null | grep -qiE 'VGA.*Intel'; then
    OFFICIAL+=(intel-media-driver libva-intel-driver vulkan-intel)
fi

say "Instalando paquetes oficiales (${#OFFICIAL[@]})..."
sudo -n pacman -Syu --needed --noconfirm --noprogressbar "${OFFICIAL[@]}"
ok "Paquetes oficiales"

# ---------------------------------------------------------------------------
# 3) Paquetes AUR (vía yay, sin preguntas interactivas)
# ---------------------------------------------------------------------------
AUR=(
    ark-git driftmusic-git floorp-bin fuzzy-pkg-finder hyprmod
    localsend-bin python-hyprland-config python-hyprland-monitors
    python-hyprland-schema python-hyprland-socket python-hyprland-state
    qbittorrent-enhanced solomd
)
say "Instalando paquetes AUR (${#AUR[@]})..."
yay -S --needed --noconfirm --answerclean None --answerdiff None "${AUR[@]}"
ok "Paquetes AUR"

# ---------------------------------------------------------------------------
# 4) Desplegar configuración del usuario
# ---------------------------------------------------------------------------
say "Desplegando dotfiles, scripts, iconos, wallpapers y perfil de Floorp..."
tar --zstd -xf "$PAYLOAD" -C "$USER_HOME" --strip-components=1 home

# Sustituir la ruta del equipo original por el $HOME real en archivos de texto
python3 - "$PAYLOAD" "$USER_HOME" <<'PY'
import os, subprocess, sys
payload, home = sys.argv[1], sys.argv[2]
files = subprocess.check_output(['tar', '--zstd', '-tf', payload], text=True).splitlines()
changed = 0
for entry in files:
    if not entry.startswith('home/'):
        continue
    rel = entry[len('home/'):]
    # rutas de directorio sin barra final
    p = os.path.join(home, rel.rstrip('/'))
    if not os.path.isfile(p) or os.path.islink(p):
        continue
    try:
        with open(p, 'rb') as f:
            data = f.read()
    except OSError:
        continue
    if b'\0' in data or b'/home/naw' not in data:
        continue
    with open(p, 'wb') as f:
        f.write(data.replace(b'/home/naw', home.encode()))
    changed += 1
print(f'  rutas adaptadas en {changed} archivos')
PY

# Tema Vanta Dark de Raspberry Pi Imager: generar el binario local parcheado y
# invalidar cachés QML antiguas (.qmlc) para que cargue la paleta monocroma.
if [[ -f "$USER_HOME/.local/share/vanta/patch-rpi-imager.py" && -x /usr/bin/rpi-imager ]]; then
    if python3 "$USER_HOME/.local/share/vanta/patch-rpi-imager.py"; then
        ok "Tema Vanta Dark para Raspberry Pi Imager"
    else
        warn "No se pudo pre-parchear rpi-imager (se aplicará en el primer lanzamiento)"
    fi
fi
ok "Configuración de usuario"

# ---------------------------------------------------------------------------
# 5) Desplegar archivos de sistema
# ---------------------------------------------------------------------------
say "Instalando tema SDDM, servicios y políticas de Floorp..."
sudo -n tar --zstd -xf "$PAYLOAD" -C / --strip-components=1 root
sudo -n chown -R root:root \
    /usr/share/sddm/themes/vanta \
    /etc/sddm.conf.d/10-vanta.conf \
    /usr/local/libexec/tdp-set \
    /etc/systemd/system/tdp.service \
    /etc/systemd/system/vanta-cpu-performance.service \
    /etc/tdp.conf /etc/tdp-defaults.conf \
    /etc/xdg/qt6ct \
    /usr/lib/floorp/distribution/policies.json
ok "Archivos de sistema"

# ---------------------------------------------------------------------------
# 6) Ajustes de sistema (idempotentes)
# ---------------------------------------------------------------------------
say "Aplicando ajustes de pacman, GRUB y servicios..."

# pacman.conf: Color, ILoveCandy, ParallelDownloads
sudo -n python3 - <<'PY'
p = '/etc/pacman.conf'
lines = open(p).read().splitlines()
out = []
seen = set()
for line in lines:
    s = line.strip()
    if s.startswith('ILoveCandy') or s.startswith('ParallelDownloads'):
        if s.startswith('ILoveCandy'):
            if 'candy' in seen: continue
            seen.add('candy')
        else:
            if 'parallel' in seen: continue
            seen.add('parallel')
            line = 'ParallelDownloads = 5'
    out.append(line)
if '[options]' in out:
    i = out.index('[options]')
    if 'candy' not in seen:
        out.insert(i + 1, 'ILoveCandy')
        seen.add('candy')
    if 'parallel' not in seen:
        out.insert(i + 2, 'ParallelDownloads = 5')
open(p, 'w').write('\n'.join(out) + '\n')
PY

# GRUB oculto, sin UUID de resume ajenos
if [[ -f /etc/default/grub ]]; then
    sudo -n python3 - <<'PY'
import re
p = '/etc/default/grub'
s = open(p).read()
s = re.sub(r"^GRUB_TIMEOUT=.*$", "GRUB_TIMEOUT='0'", s, flags=re.M)
s = re.sub(r"^GRUB_TIMEOUT_STYLE=.*$", "GRUB_TIMEOUT_STYLE=hidden", s, flags=re.M)
s = re.sub(r"^GRUB_DISTRIBUTOR=.*$", "GRUB_DISTRIBUTOR='VantOS'", s, flags=re.M)
s = re.sub(r"^GRUB_DISABLE_RECOVERY=.*$", "GRUB_DISABLE_RECOVERY='true'", s, flags=re.M)
s = re.sub(r"^GRUB_CMDLINE_LINUX_DEFAULT=.*$",
           "GRUB_CMDLINE_LINUX_DEFAULT='nowatchdog nvme_load=YES loglevel=3'",
           s, flags=re.M)
open(p, 'w').write(s)
PY
    if [[ -d /boot/grub || -f /boot/grub/grub.cfg ]]; then
        sudo -n grub-mkconfig -o /boot/grub/grub.cfg >/dev/null 2>&1 || warn "No se pudo regenerar grub.cfg"
    fi
fi

sudo -n systemctl daemon-reload
sudo -n systemctl enable --now sddm 2>/dev/null || warn "SDDM no se pudo activar ahora (se activará al reiniciar)"
sudo -n systemctl enable vanta-cpu-performance.service

# TDP solo si el hardware expone dominios RAPL Intel
if compgen -G '/sys/class/powercap/intel-rapl:*/constraint_0_power_limit_uw' >/dev/null; then
    sudo -n systemctl enable tdp.service
    sudo -n /usr/local/libexec/tdp-set apply 45 75 >/dev/null 2>&1 || true
    ok "TDP (PL1 45 W / PL2 75 W)"
else
    warn "Sin RAPL Intel: se omite tdp.service"
fi

if [[ -n "${DBUS_SESSION_BUS_ADDRESS:-}" ]]; then
    systemctl --user enable ydotool.service 2>/dev/null || true
    systemctl --user start ydotool.service 2>/dev/null || true
fi

# Navegador por defecto y shell
if command -v xdg-settings >/dev/null && [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]]; then
    xdg-settings set default-web-browser floorp.desktop 2>/dev/null || true
fi

ok "Ajustes aplicados"

# ---------------------------------------------------------------------------
# Fin
# ---------------------------------------------------------------------------
printf '\n\033[1;32m==> Instalación completa.\033[0m\n'
printf '    Usuario : %s (%s)\n' "$USER_NAME" "$USER_HOME"
printf '    Reinicia para entrar en VantOS (login Vanta Black) con todos los servicios activos.\n'
printf '    opencode NO ha sido instalado.\n\n'
