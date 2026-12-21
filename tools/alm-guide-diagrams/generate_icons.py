#!/usr/bin/env python3
"""Generate the line-icon set used by the ALM guide D2 diagrams."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent
ICONS = ROOT / "icons"
ICONS.mkdir(parents=True, exist_ok=True)

PRIMARY = "#10233f"
WHITE = "#ffffff"

PATHS = {
    "book": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15.5H6.5A2.5 2.5 0 0 0 4 21z"/><path d="M4 5.5V21"/><path d="M8 7h8M8 11h6"/>',
    "branch": '<circle cx="6" cy="5" r="2.2"/><circle cx="6" cy="19" r="2.2"/><circle cx="18" cy="8" r="2.2"/><path d="M6 7.2v9.6"/><path d="M18 10.2c0 4-3 5.2-7 5.2H6"/>',
    "intent": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2"/>',
    "layers": '<path d="M12 3 3 8l9 5 9-5z"/><path d="m3 12 9 5 9-5"/><path d="m3 16 9 5 9-5"/>',
    "package": '<path d="M21 8.5 12 3 3 8.5v7L12 21l9-5.5z"/><path d="m3 8.5 9 5.5 9-5.5"/><path d="M12 14v7"/>',
    "validate": '<path d="M12 3 4.5 6v6c0 4.3 3 7.5 7.5 9 4.5-1.5 7.5-4.7 7.5-9V6z"/><path d="m8.5 12 2.4 2.4 4.8-5"/>',
    "lock": '<rect x="5" y="10" width="14" height="11" rx="2.5"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/><circle cx="12" cy="15.5" r="1.4"/><path d="M12 16.9v1.6"/>',
    "eye": '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="2.8"/>',
    "recover": '<path d="M4 12a8 8 0 1 0 2.3-5.6"/><path d="M4 4v5h5"/>',
    "sliders": '<path d="M4 6h5M13 6h7M4 12h9M17 12h3M4 18h2M10 18h10"/><circle cx="11" cy="6" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="8" cy="18" r="2"/>',
    "database": '<ellipse cx="12" cy="5" rx="7" ry="3"/><path d="M5 5v7c0 1.7 3.1 3 7 3s7-1.3 7-3V5"/><path d="M5 12v7c0 1.7 3.1 3 7 3s7-1.3 7-3v-7"/>',
    "deploy": '<path d="M12 16V4"/><path d="m7 9 5-5 5 5"/><path d="M5 15v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"/>',
    "approval": '<circle cx="12" cy="10" r="6"/><path d="m9 10 2 2 4-4"/><path d="m8.5 15-1 6 4.5-2 4.5 2-1-6"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5.5a3 3 0 0 1 0 5.5"/><path d="M17 14.5a5.5 5.5 0 0 1 4 5.5"/>',
    "key": '<circle cx="8" cy="12" r="4"/><path d="M12 12h9M17 12v3M20 12v2"/>',
    "test": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V2h6v2"/><path d="m8.5 11 1.8 1.8 3.2-3.2"/><path d="M8.5 16h7"/>',
    "warning": '<path d="M12 3 2.5 20h19z"/><path d="M12 9v5"/><circle cx="12" cy="17" r="1" fill="currentColor" stroke="none"/>',
    "monitor": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/><path d="m6 12 3-3 3 2 4-4"/>',
    "pipeline": '<rect x="3" y="4" width="6" height="5" rx="1.5"/><rect x="15" y="4" width="6" height="5" rx="1.5"/><rect x="9" y="15" width="6" height="5" rx="1.5"/><path d="M6 9v3h12V9M12 12v3"/>',
    "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="8" cy="8" r="1.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    "folder": '<path d="M3 6a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
    "upload": '<path d="M12 16V4"/><path d="m7 9 5-5 5 5"/><path d="M4 20h16"/>',
    "download": '<path d="M12 4v12"/><path d="m7 11 5 5 5-5"/><path d="M4 20h16"/>',
    "terminal": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3M13 15h4"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.9 4.9 7 7M17 17l2.1 2.1M2 12h3M19 12h3M4.9 19.1 7 17M17 7l2.1-2.1"/>',
    "flag": '<path d="M5 21V4M5 5c5-2 9 2 14 0v9c-5 2-9-2-14 0"/>',
    "agent": '<rect x="4" y="7" width="16" height="13" rx="3"/><path d="M12 3v4M9 12h.01M15 12h.01M9 16h6"/><circle cx="12" cy="3" r="1"/>',
    "code": '<path d="m8 7-4 5 4 5M16 7l4 5-4 5M14 4l-4 16"/>',
    "mentor": '<path d="M2 9 12 4l10 5-10 5z"/><path d="M6 11v5c0 2 3 3.5 6 3.5s6-1.5 6-3.5v-5"/><path d="M22 9v6"/>',
    "scale": '<path d="M12 4v16M6 20h12M4 8h16M6 8l-2 5a3 3 0 0 0 6 0L8 8M18 8l-2 5a3 3 0 0 0 6 0l-2-5"/>',
}


def svg(paths: str, color: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" '
        f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        f"{paths}</svg>\n"
    )


def main() -> int:
    for name, paths in PATHS.items():
        (ICONS / f"{name}.svg").write_text(svg(paths, PRIMARY), encoding="utf-8", newline="\n")
        (ICONS / f"{name}-light.svg").write_text(svg(paths, WHITE), encoding="utf-8", newline="\n")
    print(f"Wrote {len(PATHS) * 2} icon files to {ICONS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
