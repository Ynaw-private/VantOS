#!/usr/bin/env python3
"""Genera los iconos SVG monocromos del tema Vanta Black para qBittorrent."""
from pathlib import Path

OUT = Path.home() / '.config/qBittorrent/vanta-black/icons'
OUT.mkdir(parents=True, exist_ok=True)

C = '#D0D0D0'
S = f'fill="none" stroke="{C}" stroke-width="1.7" stroke-linecap="square" stroke-linejoin="miter"'

G = {
    'download': f'<path {S} d="M12 3v12m-4-4 4 4 4-4M4 19h16"/>',
    'upload': f'<path {S} d="M12 21V9m-4 4 4-4 4 4M4 5h16"/>',
    'go-down': f'<path {S} d="M6 9l6 6 6-6"/>',
    'go-up': f'<path {S} d="M6 15l6-6 6 6"/>',
    'go-top': f'<path {S} d="M5 5h14M12 19V9m-4 4 4-4 4 4"/>',
    'go-bottom': f'<path {S} d="M5 19h14M12 5v10m-4-4 4 4 4-4"/>',
    'plus': f'<path {S} d="M12 5v14M5 12h14"/>',
    'minus': f'<path {S} d="M5 12h14"/>',
    'cross': f'<path {S} d="M6 6l12 12M18 6L6 18"/>',
    'check': f'<path {S} d="M4 12l5 5L20 6"/>',
    'play': f'<path {S} d="M7 4l13 8-13 8z"/>',
    'pause': f'<rect {S} x="6" y="4" width="4" height="16"/><rect {S} x="14" y="4" width="4" height="16"/>',
    'stop': f'<rect {S} x="5" y="5" width="14" height="14"/>',
    'square': f'<rect {S} x="4" y="4" width="16" height="16"/>',
    'dot': f'<circle cx="12" cy="12" r="5" fill="{C}"/>',
    'ring': f'<circle {S} cx="12" cy="12" r="8"/>',
    'gear': f'<circle {S} cx="12" cy="12" r="3"/><path {S} d="M12 2v4m0 12v4M2 12h4m12 0h4M5 5l3 3m8 8 3 3M19 5l-3 3m-8 8-3 3"/>',
    'search': f'<circle {S} cx="10.5" cy="10.5" r="6"/><path {S} d="M15 15l5 5"/>',
    'link': f'<path {S} d="M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-2 2m3 3a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l2-2"/>',
    'lock': f'<rect {S} x="5" y="10" width="14" height="10"/><path {S} d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    'warning': f'<path {S} d="M12 3L2 20h20z"/><path {S} d="M12 9v5m0 3v1"/>',
    'info': f'<circle {S} cx="12" cy="12" r="9"/><path {S} d="M12 11v6m0-9v1"/>',
    'eye': f'<path {S} d="M2 12s4-6 10-6 10 6 10 6-4 6-10 6-10-6-10-6z"/><circle {S} cx="12" cy="12" r="2.5"/>',
    'refresh': f'<path {S} d="M20 11a8 8 0 1 0-2 6M20 4v7h-7"/>',
    'chart': f'<path {S} d="M3 20h18M5 16V9m5 7V5m5 11v-5m5 5V7"/>',
    'folder': f'<path {S} d="M3 6h7l2 2h9v12H3z"/>',
    'file': f'<path {S} d="M6 3h8l5 5v13H6zM14 3v5h5"/>',
    'network': f'<circle {S} cx="12" cy="5" r="2"/><circle {S} cx="5" cy="19" r="2"/><circle {S} cx="19" cy="19" r="2"/><path {S} d="M12 7v5m0 0-7 5m7-5 7 5"/>',
    'peers': f'<circle {S} cx="9" cy="8" r="3"/><circle {S} cx="17" cy="9" r="2.5"/><path {S} d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6M15 15c3 0 6 2 6 5"/>',
    'magnet': f'<path {S} d="M6 4v9a6 6 0 0 0 12 0V4M6 8h4m4 0h4"/>',
    'rss': f'<circle cx="6" cy="18" r="2" fill="{C}"/><path {S} d="M4 11a9 9 0 0 1 9 9M4 4a16 16 0 0 1 16 16"/>',
    'tag': f'<path {S} d="M3 3h9l9 9-9 9-9-9z"/><circle cx="8" cy="8" r="1.5" fill="{C}"/>',
    'clock': f'<circle {S} cx="12" cy="12" r="9"/><path {S} d="M12 7v5l4 2"/>',
    'lines': f'<path {S} d="M4 6h16M4 12h16M4 18h16"/>',
    'filter': f'<path {S} d="M3 5h18l-7 8v6l-4 2v-8z"/>',
    'shield': f'<path {S} d="M12 2l8 3v7c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10V5z"/>',
    'hash': f'<path {S} d="M9 3L7 21M17 3l-2 18M4 9h16M3 15h16"/>',
    'cookie': f'<circle {S} cx="12" cy="12" r="9"/><circle cx="9" cy="9" r="1" fill="{C}"/><circle cx="15" cy="10" r="1" fill="{C}"/><circle cx="11" cy="15" r="1" fill="{C}"/>',
    'tray': f'<path {S} d="M3 13h5l2 3h4l2-3h5v7H3zM3 13l3-9h12l3 9"/>',
    'transfer': f'<path {S} d="M4 8h16m0 0-4-4m4 4-4 4M20 16H4m0 0 4-4m-4 4 4 4"/>',
}

MAP = {
    'application-exit': 'cross', 'application-rss': 'rss', 'application-url': 'link',
    'browser-cookies': 'cookie', 'chart-line': 'chart', 'checked-completed': 'check',
    'configure': 'gear', 'connected': 'network', 'dialog-warning': 'warning',
    'directory': 'folder', 'disconnected': 'cross', 'download': 'download',
    'downloading': 'download', 'edit-clear': 'cross', 'edit-copy': 'file',
    'edit-find': 'search', 'edit-rename': 'lines', 'error': 'warning',
    'fileicon': 'file', 'filter-active': 'filter', 'filter-all': 'lines',
    'filter-inactive': 'filter', 'filter-stalled': 'clock',
    'firewalled': 'shield', 'folder-documents': 'folder', 'folder-new': 'folder',
    'folder-remote': 'network', 'force-recheck': 'refresh', 'go-bottom': 'go-bottom',
    'go-down': 'go-down', 'go-top': 'go-top', 'go-up': 'go-up', 'hash': 'hash',
    'help-about': 'info', 'help-contents': 'info', 'insert-link': 'link',
    'ip-blocked': 'cross', 'list-add': 'plus', 'list-remove': 'minus',
    'loading': 'refresh', 'mail-inbox': 'tray', 'name': 'lines',
    'network-connect': 'network', 'network-server': 'network',
    'object-locked': 'lock', 'pause-session': 'pause', 'paused': 'pause',
    'peers': 'peers', 'peers-add': 'peers', 'peers-remove': 'peers',
    'plugins': 'square', 'preferences-advanced': 'gear',
    'preferences-bittorrent': 'transfer', 'preferences-desktop': 'gear',
    'preferences-webui': 'network', 'qbittorrent-tray': 'transfer',
    'qbittorrent-tray-mono': 'transfer', 'qbittorrent-tray-light': 'transfer',
    'qbittorrent-tray-dark': 'transfer', 'queued': 'clock', 'ratio': 'chart',
    'reannounce': 'refresh', 'rss_read_article': 'rss', 'rss_unread_article': 'rss',
    'security-high': 'shield', 'security-low': 'warning', 'set-location': 'folder',
    'slow': 'clock', 'slow_off': 'clock', 'speedometer': 'chart',
    'stalledDL': 'download', 'stalledUP': 'upload', 'stopped': 'stop',
    'system-log-out': 'cross', 'tags': 'tag', 'task-complete': 'check',
    'task-reject': 'cross', 'torrent-creator': 'plus', 'torrent-magnet': 'magnet',
    'torrent-start': 'play', 'torrent-start-forced': 'play', 'torrent-stop': 'stop',
    'tracker-error': 'warning', 'tracker-warning': 'warning',
    'trackerless': 'warning', 'trackers': 'network', 'upload': 'upload',
    'view-categories': 'tag', 'view-preview': 'eye', 'view-refresh': 'refresh',
    'view-statistics': 'chart', 'wallet-open': 'folder',
}

for name, glyph in MAP.items():
    body = G[glyph]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
           f'width="24" height="24">{body}</svg>\n')
    (OUT / f'{name}.svg').write_text(svg)

print(f'Generados {len(MAP)} iconos monocromos en {OUT}')
