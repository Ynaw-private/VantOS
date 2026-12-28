#!/usr/bin/env python3
"""Aplica el tema Vanta Dark (monocromo oscuro) a Raspberry Pi Imager.

rpi-imager 2.x usa un singleton QML propio (`Style.qml`) cuyos colores de fondo
blanco (#ffffff), acento rojo Raspberry (#ab1e3a), selección azul y verificación
verde están incrustados y NO dependen de qt6ct ni de Qt Quick Controls Material.
Además el `Style.qml` fuente viaja comprimido con Zstandard en recursos Qt
(`qrc:/qt/qml/RpiImager/Style.qml`) y Qt compila/cachea desde ahí (por eso solo
cambiar strings del AOT o de qt6ct no tenía efecto).

Este script crea una copia local parcheada en ~/.local/lib/vanta/rpi-imager-bin
(sin tocar /usr/bin/rpi-imager ni requerir root):
  1. Reescribe la paleta de `Style.qml` dentro de su recurso zstd y recompone
     el recurso (cabecera big-endian de tamaño comprimido actualizada, relleno
     con ceros en el hueco original; nunca desplaza offsets del binario).
  2. Pasa a monocromo los colores fijos de banners/avisos QML y bordes.
  3. Actualiza también los literales del pool AOT (por consistencia).
  4. Borra la caché de disco QML (.qmlc) para que Qt recompile desde el recurso
     ya parcheado.

El wrapper ~/.local/bin/rpi-imager lanza esta copia y la regenera automáticamente
si `/usr/bin/rpi-imager` se actualiza.
"""
import ctypes
import glob
import os
import re
import struct
import sys

SRC = "/usr/bin/rpi-imager"
DST = os.path.expanduser("~/.local/lib/vanta/rpi-imager-bin")

# Paleta Vanta Dark monocroma para Style.qml (property name -> valor QML sin comillas externas)
PALETTE = {
    "mainBackgroundColor": "#0d0d0d",
    "raspberryRed": "#e0e0e0",
    "buttonBackgroundColor": "#141414",
    "buttonForegroundColor": "#e0e0e0",
    "buttonFocusedBackgroundColor": "#262626",
    "buttonHoveredBackgroundColor": "#1e1e1e",
    "button2BackgroundColor": "#e0e0e0",
    "button2ForegroundColor": "#0d0d0d",
    "button2FocusedBackgroundColor": "#bfbfbf",
    "button2HoveredBackgroundColor": "#ffffff",
    "button2HoveredForegroundColor": "#0d0d0d",
    "raspberryRedHighlight": "#cccccc",
    "titleBackgroundColor": "#141414",
    "titleSeparatorColor": "#2a2a2a",
    "popupBorderColor": "#2e2e2e",
    "listViewRowBackgroundColor": "#0d0d0d",
    "listViewHoverRowBackgroundColor": "#1a1a1a",
    "listViewHighlightColor": "#2a2a2a",
    "textDescriptionColor": "#b5b5b5",
    "sidebarActiveBackgroundColor": "#e0e0e0",
    "sidebarTextOnActiveColor": "#000000",
    "sidebarTextOnInactiveColor": "#cccccc",
    "sidebarTextDisabledColor": "#4a4a4a",
    "sidebarControlBorderColor": "#4a4a4a",
    "sidebarBackgroundColour": "#0d0d0d",
    "sidebarBorderColour": "#2a2a2a",
    "textMetadataColor": "#8c8c8c",
    "subtitleColor": "#e0e0e0",
    "progressBarTextColor": "#ffffff",
    "progressBarVerifyForegroundColor": "#d8d8d8",
    "progressBarBackgroundColor": "#5a5a5a",
    "progressBarWritingForegroundColor": "#b0b0b0",
    "progressBarTrackColor": "#242424",
    "lanbarBackgroundColor": "#1a1a1a",
    "formLabelColor": "#e0e0e0",
    # Error banner lleva texto "white" incrustado: fondo gris oscuro monocromo.
    "formLabelErrorColor": "#3a3a3a",
    "formLabelDisabledColor": "#666666",
    "formControlActiveColor": "#d8d8d8",
    "focusOutlineColor": "#a0a0a0",
}

# Literales de otros QML (avisos OTP/operación) -> monocromo legible
MISC_REPLACEMENTS = [
    (b'"#FFEBEE"', b'"#1c1c1c"'),
    (b'"#C62828"', b'"#d8d8d8"'),
    (b'"#FFA500"', b'"#d8d8d8"'),
    (b'"#bdbebf"', b'"#555555"'),
]


def load_libzstd():
    lib = ctypes.CDLL("libzstd.so.1")
    lib.ZSTD_findFrameCompressedSize.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    lib.ZSTD_findFrameCompressedSize.restype = ctypes.c_size_t
    lib.ZSTD_decompress.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t]
    lib.ZSTD_decompress.restype = ctypes.c_size_t
    lib.ZSTD_getFrameContentSize.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    lib.ZSTD_getFrameContentSize.restype = ctypes.c_ulonglong
    lib.ZSTD_compressBound.argtypes = [ctypes.c_size_t]
    lib.ZSTD_compressBound.restype = ctypes.c_size_t
    lib.ZSTD_compress.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]
    lib.ZSTD_compress.restype = ctypes.c_size_t
    lib.ZSTD_isError.argtypes = [ctypes.c_size_t]
    lib.ZSTD_isError.restype = ctypes.c_uint
    return lib


LIB = load_libzstd()


def zstd_decompress(buf: bytes, expected_max: int = 500000) -> bytes | None:
    src = ctypes.c_char_p(buf)
    usz = LIB.ZSTD_getFrameContentSize(src, len(buf))
    if usz == 0 or usz > expected_max or usz == 0xFFFFFFFFFFFFFFFF:
        return None
    out = ctypes.create_string_buffer(usz)
    got = LIB.ZSTD_decompress(out, usz, src, len(buf))
    if LIB.ZSTD_isError(got):
        return None
    return out.raw[:got]


def zstd_compress(data: bytes, level: int) -> bytes | None:
    cap = LIB.ZSTD_compressBound(len(data))
    out = ctypes.create_string_buffer(cap)
    got = LIB.ZSTD_compress(out, cap, data, len(data), level)
    if LIB.ZSTD_isError(got):
        return None
    return out.raw[:got]


def apply_misc(text: str) -> str:
    for old, new in MISC_REPLACEMENTS:
        text = text.replace(old.decode(), new.decode())
    return text


def patch_style_source(src: str) -> str:
    def repl(m):
        prop, val = m.group(1), m.group(2)
        if prop in PALETTE:
            v = PALETTE[prop]
            if v.startswith("#"):
                return f'{m.group(0)[:m.group(0).index(":")+2]}"{v}"'
            return f'{m.group(0)[:m.group(0).index(":")+2]}{v}'
        return m.group(0)

    src = re.sub(r'readonly property color (\w+): ("[^"]*"|#[0-9a-fA-F]+|\w+)', repl, src)
    return apply_misc(src)


def clear_qmlcache() -> int:
    removed = 0
    patterns = [
        os.path.expanduser("~/.cache/Raspberry Pi/Raspberry Pi Imager/qmlcache/*.qmlc"),
        os.path.expanduser("~/.cache/rpi-imager/qmlcache/*.qmlc"),
    ]
    for pat in patterns:
        for qmlc in glob.glob(pat):
            try:
                os.remove(qmlc)
                removed += 1
            except OSError:
                pass
    return removed


def patch(src: str = SRC, dst: str = DST) -> bool:
    if not os.path.exists(src):
        print(f"No existe {src}; instala rpi-imager primero.", file=sys.stderr)
        return False
    data = bytearray(open(src, "rb").read())

    # 1) Localizar Style.qml dentro de los recursos zstd de qrc: (cabecera BE32 tamaño)
    magic = b"\x28\xb5\x2f\xfd"
    pos = 0
    patched_style = False
    misc_frames = 0
    while True:
        i = data.find(magic, pos)
        if i < 0:
            break
        pos = i + 4
        if i < 4:
            continue
        hdr = struct.unpack_from(">I", data, i - 4)[0]
        buf = bytes(data[i:i + min(len(data) - i, 1000000)])
        cbuf = ctypes.create_string_buffer(buf, len(buf))
        csz = LIB.ZSTD_findFrameCompressedSize(cbuf, len(buf))
        if LIB.ZSTD_isError(csz) or hdr != csz:
            continue
        raw = zstd_decompress(bytes(data[i:i + csz]))
        if raw is None or (b"import QtQuick" not in raw and b"pragma Singleton" not in raw):
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if 'readonly property color mainBackgroundColor: "#ffffff"' in text:
            new_text = patch_style_source(text)
            for k in PALETTE:
                if k not in new_text:
                    pass
            for missing in ('mainBackgroundColor: "#0d0d0d"', 'formLabelColor: "#e0e0e0"'):
                if missing not in new_text:
                    print(f"Error parcheando Style.qml: falta {missing}", file=sys.stderr)
                    return False
        else:
            new_text = apply_misc(text)
            if new_text == text:
                continue

        new_bytes = new_text.encode("utf-8")
        comp = None
        for level in (19, 20, 21, 22):
            cand = zstd_compress(new_bytes, level)
            if cand is not None and len(cand) <= csz:
                comp = cand
                break
        if comp is None:
            print(f"El QML recompuesto ({len(new_bytes)} B) supera el hueco zstd de {csz} B", file=sys.stderr)
            return False

        # Escribir recurso: mismo offset, nuevo tamaño en hdr BE32 y ceros de relleno
        struct.pack_into(">I", data, i - 4, len(comp))
        data[i:i + csz] = comp + b"\x00" * (csz - len(comp))
        if new_text != text:
            if 'mainBackgroundColor: "#0d0d0d"' in new_text:
                patched_style = True
            else:
                misc_frames += 1

    if not patched_style:
        print("No se encontró Style.qml en recursos zstd (versión no soportada).", file=sys.stderr)
        return False

    # 2) Actualizar también literales UTF-16 del pool AOT (misma longitud) por coherencia.
    pool_swaps = [
        ("#ffffff", "#0d0d0d"), ("#ab1e3a", "#e0e0e0"), ("#d1dcfb", "#262626"),
        ("#f2f2f2", "#1e1e1e"), ("#8f122c", "#bfbfbf"), ("#eac7ce", "#ffffff"),
        ("#d64561", "#cccccc"), ("#f5f5f5", "#141414"), ("#afafaf", "#2a2a2a"),
        ("#dcdcdc", "#2e2e2e"), ("#BACCE7", "#2a2a2a"), ("#1a1a1a", "#b5b5b5"),
        ("#FFFFFF", "#000000"), ("#E0E0E0", "#4a4a4a"), ("#767676", "#4a4a4a"),
        ("#646464", "#8c8c8c"), ("#6cc04a", "#d8d8d8"), ("#ffffe3", "#1a1a1a"),
        ("#1955AE", "#d8d8d8"), ("#0078d4", "#a0a0a0"),
    ]
    anchor = struct.pack("<I", 36) + "expression for buttonBackgroundColor".encode("utf-16le")
    ai = data.find(anchor)
    if ai >= 0:
        lo, hi = max(0, ai - 40000), min(len(data), ai + 80000)
        for old_s, new_s in pool_swaps:
            needle = struct.pack("<I", len(old_s)) + old_s.encode("utf-16le")
            pi = data.find(needle, lo, hi)
            if pi >= 0:
                nb = new_s.encode("utf-16le")
                data[pi + 4:pi + 4 + len(nb)] = nb

    # 3) Bordes #bdbebf en recursos QML sin comprimir (misma longitud de bytes)
    raw_border_old = b'"#bdbebf"'
    raw_border_new = b'"#555555"'
    start = 0
    while True:
        ri = data.find(raw_border_old, start)
        if ri < 0:
            break
        # Solo en bloques QML legibles
        window = bytes(data[max(0, ri - 2000):ri + 2000])
        if b"import QtQuick" in window:
            data[ri:ri + len(raw_border_new)] = raw_border_new
        start = ri + len(raw_border_new)

    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.chmod(tmp, 0o755)
    os.replace(tmp, dst)
    removed = clear_qmlcache()
    print(f"Tema Vanta Dark aplicado en {dst} (Style.qml + {misc_frames} QML auxiliares, "
          f"{removed} .qmlc de caché eliminados)")
    return True


if __name__ == "__main__":
    sys.exit(0 if patch() else 1)
