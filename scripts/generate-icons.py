#!/usr/bin/env python3
"""
Beonux Two-Tier Icon System Generator (v3 — 100% original, MIT-licenced):
- Smooth 4-cubic-Bezier continuous-curvature squircle (no 130-point polylines)
- 30-degree-separated muted ceramic colour wheel (zero dock hue collisions)
- Glazed ceramic material: +12% vertical gradient, top radial sheen, 1px top
  specular highlight, bottom inner shadow, translucent glyph fills, and baked
  SVG drop shadow inside the 10px tile margin
- Per-glyph optical scaling (~56-58% tile fill) + hand-tuned 16x16 & 24x24
  small-size app icons with heavier strokes
- Complete Ceramic Places (folders with embossed glyphs) + Beonux Symbols
  (`16/symbolic/`, `24/symbolic/`, using `currentColor`)
- Optional `Beonux-Mono` & `Beonux-Mono-Light` themes + `--plate` helper for
  third-party foreign icons.
"""

import os
import sys

# Smooth 4-cubic-Bezier continuous-curvature squircle (108x108 centred in 128x128, 10px margin)
# Exact superellipse (n ~ 5) handle factor k = 0.88: smooth at any zoom (512px, 4K+)
SQUIRCLE_128 = (
    "M 64 10 "
    "C 111.5 10, 118 16.5, 118 64 "
    "C 118 111.5, 111.5 118, 64 118 "
    "C 16.5 118, 10 111.5, 10 64 "
    "C 10 16.5, 16.5 10, 64 10 Z"
)

SQUIRCLE_INNER_128 = (
    "M 64 11 "
    "C 110.6 11, 117 17.4, 117 64 "
    "C 117 110.6, 110.6 117, 64 117 "
    "C 17.4 117, 11 110.6, 11 64 "
    "C 11 17.4, 17.4 11, 64 11 Z"
)

# 30-degree-spaced Beonux Ceramic Hue Wheel (documented in docs/DESIGN-SYSTEM.md)
# Every glyph includes subtle translucent fill (`fill="var(--gfill)"`) for glazed relief,
# plus per-glyph optical scale (target ~56-58% of tile width) and crisp small-size variants.
APPS = {
    "kitty": {
        "hue": "Obsidian (Neutral)",
        "top": "#2a303c",
        "bot": "#14171f",
        "scale": 2.75,
        "glyph": """
            <polyline points="5.5 8 10.5 12 5.5 16" fill="none"/>
            <line x1="12.5" y1="16" x2="18.5" y2="16"/>
        """,
    },
    "beonux-ctl": {
        "hue": "Brushed Silver-Titanium (Neutral Light)",
        "top": "#7d8696",
        "bot": "#525a68",
        "scale": 2.55,
        # Simplified 6-tooth gear + single ring (razor-crisp at 16px & 32px)
        "glyph": """
            <circle cx="12" cy="12" r="5.6" fill="var(--gfill)"/>
            <circle cx="12" cy="12" r="2.4" fill="none"/>
            <path d="M 12 3.8 V 6.2 M 12 17.8 V 20.2 M 4.9 7.9 L 7 9.1 M 17 14.9 L 19.1 16.1 M 19.1 7.9 L 17 9.1 M 7 14.9 L 4.9 16.1" fill="none"/>
        """,
    },
    "beonux-hardware": {
        "hue": "Graphite-Teal (188 deg dark)",
        "top": "#2d6068",
        "bot": "#183b41",
        "scale": 2.55,
        # Simplified silicon die with 2 bold pins per side (zero 32px fuzz)
        "glyph": """
            <rect x="6" y="6" width="12" height="12" rx="2.6" fill="var(--gfill)"/>
            <rect x="9.5" y="9.5" width="5" height="5" rx="1" fill="none"/>
            <path d="M 9.5 3.4 V 6 M 14.5 3.4 V 6 M 9.5 18 V 20.6 M 14.5 18 V 20.6 M 3.4 9.5 H 6 M 3.4 14.5 H 6 M 18 9.5 H 20.6 M 18 14.5 H 20.6" fill="none"/>
        """,
    },
    "yazi": {
        "hue": "Cobalt Blue (216 deg)",
        "top": "#2e78e6",
        "bot": "#1852b0",
        "scale": 2.55,
        "glyph": """
            <rect x="3.8" y="4.8" width="16.4" height="14.4" rx="2.6" fill="var(--gfill)"/>
            <line x1="9.6" y1="4.8" x2="9.6" y2="19.2"/>
            <line x1="12.5" y1="9.2" x2="17.2" y2="9.2"/>
            <line x1="12.5" y1="12.6" x2="17.2" y2="12.6"/>
            <line x1="12.5" y1="16" x2="15.4" y2="16"/>
        """,
    },
    "beonux-updates": {
        "hue": "Glacial Cyan (190 deg)",
        "top": "#169db2",
        "bot": "#0c6d7d",
        "scale": 2.60,
        "glyph": """
            <polygon points="12 4.5 19.5 8.2 12 11.9 4.5 8.2" fill="var(--gfill)"/>
            <polyline points="4.5 12.2 12 15.9 19.5 12.2" fill="none"/>
            <polyline points="4.5 16.2 12 19.9 19.5 16.2" fill="none"/>
        """,
    },
    "beonux-security": {
        "hue": "Emerald Jade (153 deg)",
        "top": "#209c64",
        "bot": "#126b42",
        "scale": 2.60,
        "glyph": """
            <path d="M 12 3.8 L 18.4 6.4 V 11.6 C 18.4 15.6 15.6 18.9 12 20.3 C 8.4 18.9 5.6 15.6 5.6 11.6 V 6.4 Z" fill="var(--gfill)"/>
            <polyline points="9.2 12.2 11.2 14.2 15.2 9.8" fill="none"/>
        """,
    },
    "beonux-power": {
        "hue": "Warm Amber-Gold (41 deg)",
        "top": "#e0a11b",
        "bot": "#ad730a",
        "scale": 2.60,
        "glyph": """
            <path d="M 4.6 15.5 A 7.6 7.6 0 1 1 19.4 15.5 Z" fill="var(--gfill)" stroke="none"/>
            <path d="M 4.6 15.5 A 7.6 7.6 0 1 1 19.4 15.5" fill="none"/>
            <line x1="12" y1="14.5" x2="16.2" y2="9.8"/>
            <circle cx="12" cy="14.5" r="1.4" fill="currentColor"/>
        """,
    },
    "beonux-apps": {
        "hue": "Terracotta Coral-Red (9 deg)",
        "top": "#df533c",
        "bot": "#ab301e",
        "scale": 2.50,
        "glyph": """
            <rect x="4.5" y="4.5" width="6" height="6" rx="1.6" fill="var(--gfill)"/>
            <rect x="13.5" y="4.5" width="6" height="6" rx="1.6" fill="var(--gfill)"/>
            <rect x="4.5" y="13.5" width="6" height="6" rx="1.6" fill="var(--gfill)"/>
            <rect x="13.5" y="13.5" width="6" height="6" rx="1.6" fill="var(--gfill)"/>
        """,
    },
    "beonux-dotfiles": {
        "hue": "Rose Magenta (336 deg)",
        "top": "#c9447a",
        "bot": "#8e2550",
        "scale": 2.55,
        "glyph": """
            <path d="M 6.5 4 H 13.8 L 18 8.2 V 18.8 C 18 19.5 17.5 20 16.8 20 H 6.5 C 5.8 20 5.3 19.5 5.3 18.8 V 5.2 C 5.3 4.5 5.8 4 6.5 4 Z" fill="var(--gfill)"/>
            <polyline points="13.8 4 13.8 8.2 18 8.2" fill="none"/>
            <path d="M 8.5 14 C 9.3 12.6 10.6 12.6 11.7 13.8 C 12.8 15 14.1 15 14.9 13.6" fill="none"/>
        """,
    },
    "helix": {
        "hue": "Royal Indigo-Violet (250 deg)",
        "top": "#6d56e8",
        "bot": "#4732b5",
        "scale": 2.65,
        "glyph": """
            <polyline points="8.5 7 4.5 12 8.5 17" fill="none"/>
            <polyline points="15.5 7 19.5 12 15.5 17" fill="none"/>
            <line x1="12" y1="6.5" x2="12" y2="17.5"/>
        """,
    },
    "google-chrome": {
        "hue": "Glacial Cyan-Blue (205 deg)",
        "top": "#3a8df5",
        "bot": "#1a5cc2",
        "scale": 2.60,
        "glyph": """
            <circle cx="12" cy="12" r="6.5" fill="var(--gfill)"/>
            <circle cx="12" cy="12" r="2.6" fill="none"/>
            <line x1="12" y1="5.5" x2="18.2" y2="9.2"/>
            <line x1="7.2" y1="7.8" x2="10.2" y2="13.8"/>
            <line x1="14.2" y1="13.2" x2="11.4" y2="18.4"/>
        """,
    },
    "com.google.Chrome": {
        "hue": "Glacial Cyan-Blue (205 deg)",
        "top": "#3a8df5",
        "bot": "#1a5cc2",
        "scale": 2.60,
        "glyph": """
            <circle cx="12" cy="12" r="6.5" fill="var(--gfill)"/>
            <circle cx="12" cy="12" r="2.6" fill="none"/>
            <line x1="12" y1="5.5" x2="18.2" y2="9.2"/>
            <line x1="7.2" y1="7.8" x2="10.2" y2="13.8"/>
            <line x1="14.2" y1="13.2" x2="11.4" y2="18.4"/>
        """,
    },
    "wordcraft": {
        "hue": "Cobalt Blue (216 deg)",
        "top": "#3a8df5",
        "bot": "#1a5cc2",
        "scale": 2.55,
        "glyph": """
            <path d="M 6.5 4.5 H 14.5 L 18 8 V 19 C 18 19.6 17.6 20 17 20 H 6.5 C 5.9 20 5.5 19.6 5.5 19 V 5.5 C 5.5 4.9 5.9 4.5 6.5 4.5 Z" fill="var(--gfill)"/>
            <line x1="8.5" y1="10.5" x2="15.5" y2="10.5"/>
            <line x1="8.5" y1="13.5" x2="15.5" y2="13.5"/>
            <line x1="8.5" y1="16.5" x2="13" y2="16.5"/>
        """,
    },
    "pdfcraft": {
        "hue": "Terracotta Coral-Red (9 deg)",
        "top": "#f2694b",
        "bot": "#c23a22",
        "scale": 2.55,
        "glyph": """
            <path d="M 6.5 4.5 H 14.5 L 18 8 V 19 C 18 19.6 17.6 20 17 20 H 6.5 C 5.9 20 5.5 19.6 5.5 19 V 5.5 C 5.5 4.9 5.9 4.5 6.5 4.5 Z" fill="var(--gfill)"/>
            <path d="M 8.5 15.5 C 10.5 10.5 13.5 10.5 15.5 15.5" fill="none"/>
            <line x1="9.5" y1="13.5" x2="14.5" y2="13.5"/>
        """,
    },
    "gridcraft": {
        "hue": "Emerald Jade (153 deg)",
        "top": "#2db37a",
        "bot": "#157a4e",
        "scale": 2.55,
        "glyph": """
            <rect x="5.5" y="6" width="13" height="12" rx="1.5" fill="var(--gfill)"/>
            <line x1="5.5" y1="10.5" x2="18.5" y2="10.5"/>
            <line x1="5.5" y1="14.5" x2="18.5" y2="14.5"/>
            <line x1="11" y1="6" x2="11" y2="18"/>
        """,
    },
    "deckcraft": {
        "hue": "Warm Amber-Gold (41 deg)",
        "top": "#f5b23a",
        "bot": "#c98410",
        "scale": 2.55,
        "glyph": """
            <rect x="5" y="6.5" width="14" height="10" rx="1.5" fill="var(--gfill)"/>
            <line x1="12" y1="16.5" x2="12" y2="19.5"/>
            <line x1="8.5" y1="19.5" x2="15.5" y2="19.5"/>
        """,
    },
    "photocraft": {
        "hue": "Glacial Cyan (190 deg)",
        "top": "#1fb5c4",
        "bot": "#0e7f8c",
        "scale": 2.55,
        "glyph": """
            <rect x="5" y="6" width="14" height="12" rx="2" fill="var(--gfill)"/>
            <circle cx="9.5" cy="10" r="1.4" fill="none"/>
            <polyline points="6 16.5 10.5 12 13.5 14.8 15.5 12.8 18 16.5" fill="none"/>
        """,
    },
    "vectorcraft": {
        "hue": "Royal Indigo-Violet (250 deg)",
        "top": "#7a68f0",
        "bot": "#4c37c0",
        "scale": 2.55,
        "glyph": """
            <path d="M 6 17 C 6 10 18 14 18 7" fill="none"/>
            <circle cx="6" cy="17" r="1.6" fill="var(--gfill)"/>
            <circle cx="18" cy="7" r="1.6" fill="var(--gfill)"/>
            <rect x="10.4" y="10.4" width="3.2" height="3.2" fill="var(--gfill)"/>
        """,
    },
    "designcraft": {
        "hue": "Rose Magenta (336 deg)",
        "top": "#d2558c",
        "bot": "#962a5a",
        "scale": 2.55,
        "glyph": """
            <rect x="5.5" y="5.5" width="6" height="13" rx="1" fill="var(--gfill)"/>
            <rect x="13" y="5.5" width="5.5" height="6" rx="1" fill="var(--gfill)"/>
            <rect x="13" y="13" width="5.5" height="5.5" rx="1" fill="var(--gfill)"/>
        """,
    },
    "figcraft": {
        "hue": "Royal Indigo-Violet (250 deg)",
        "top": "#7a68f0",
        "bot": "#4c37c0",
        "scale": 2.55,
        "glyph": """
            <rect x="7.5" y="5" width="4.5" height="4.5" rx="2.2" fill="var(--gfill)"/>
            <rect x="12" y="5" width="4.5" height="4.5" rx="2.2" fill="var(--gfill)"/>
            <rect x="7.5" y="9.5" width="4.5" height="4.5" rx="2.2" fill="var(--gfill)"/>
            <circle cx="14.2" cy="11.7" r="2.2" fill="var(--gfill)"/>
            <path d="M 7.5 14 H 12 V 16.5 C 12 17.8 11 18.8 9.7 18.8 C 8.5 18.8 7.5 17.8 7.5 16.5 Z" fill="var(--gfill)"/>
        """,
    },
    "cadcraft": {
        "hue": "Graphite-Teal (188 deg)",
        "top": "#2d6068",
        "bot": "#183b41",
        "scale": 2.55,
        "glyph": """
            <polygon points="12 5 18.5 8.8 18.5 15.2 12 19 5.5 15.2 5.5 8.8" fill="var(--gfill)"/>
            <polyline points="5.5 8.8 12 12.2 18.5 8.8" fill="none"/>
            <line x1="12" y1="12.2" x2="12" y2="19"/>
        """,
    },
    "filmcraft": {
        "hue": "Terracotta Coral-Red (9 deg)",
        "top": "#f2694b",
        "bot": "#c23a22",
        "scale": 2.55,
        "glyph": """
            <rect x="5" y="6" width="14" height="12" rx="1.8" fill="var(--gfill)"/>
            <polygon points="10.2 9.2 15.5 12 10.2 14.8" fill="none"/>
        """,
    },
    "soundcraft": {
        "hue": "Warm Amber-Gold (41 deg)",
        "top": "#f5b23a",
        "bot": "#c98410",
        "scale": 2.55,
        "glyph": """
            <line x1="6" y1="10" x2="6" y2="14"/>
            <line x1="9" y1="7.5" x2="9" y2="16.5"/>
            <line x1="12" y1="5.5" x2="12" y2="18.5"/>
            <line x1="15" y1="8" x2="15" y2="16"/>
            <line x1="18" y1="10" x2="18" y2="14"/>
        """,
    },
    "loopcraft": {
        "hue": "Rose Magenta (336 deg)",
        "top": "#d2558c",
        "bot": "#962a5a",
        "scale": 2.55,
        "glyph": """
            <rect x="5.5" y="5.5" width="5.5" height="5.5" rx="1.2" fill="var(--gfill)"/>
            <rect x="13" y="5.5" width="5.5" height="5.5" rx="1.2" fill="var(--gfill)"/>
            <rect x="5.5" y="13" width="5.5" height="5.5" rx="1.2" fill="var(--gfill)"/>
            <rect x="13" y="13" width="5.5" height="5.5" rx="1.2" fill="var(--gfill)"/>
        """,
    },
    "lightcraft": {
        "hue": "Glacial Cyan (190 deg)",
        "top": "#1fb5c4",
        "bot": "#0e7f8c",
        "scale": 2.55,
        "glyph": """
            <circle cx="12" cy="12" r="4.2" fill="var(--gfill)"/>
            <line x1="12" y1="4.8" x2="12" y2="6.4"/>
            <line x1="12" y1="17.6" x2="12" y2="19.2"/>
            <line x1="4.8" y1="12" x2="6.4" y2="12"/>
            <line x1="17.6" y1="12" x2="19.2" y2="12"/>
        """,
    },
    "effectcraft": {
        "hue": "Royal Indigo-Violet (250 deg)",
        "top": "#7a68f0",
        "bot": "#4c37c0",
        "scale": 2.55,
        "glyph": """
            <polygon points="12 5 14 10 19 12 14 14 12 19 10 14 5 12 10 10" fill="var(--gfill)"/>
        """,
    },
    "anicraft": {
        "hue": "Warm Amber-Gold (41 deg)",
        "top": "#f5b23a",
        "bot": "#c98410",
        "scale": 2.55,
        "glyph": """
            <circle cx="9" cy="14" r="3.5" fill="var(--gfill)"/>
            <circle cx="14.5" cy="9.5" r="4" fill="var(--gfill)"/>
        """,
    },
    "texturecraft": {
        "hue": "Emerald Jade (153 deg)",
        "top": "#2db37a",
        "bot": "#157a4e",
        "scale": 2.55,
        "glyph": """
            <rect x="6" y="6" width="12" height="12" rx="1.5" fill="var(--gfill)"/>
            <line x1="6" y1="12" x2="18" y2="12"/>
            <line x1="12" y1="6" x2="12" y2="18"/>
        """,
    },
    "materialcraft": {
        "hue": "Graphite-Teal (188 deg)",
        "top": "#2d6068",
        "bot": "#183b41",
        "scale": 2.55,
        "glyph": """
            <circle cx="12" cy="12" r="6" fill="var(--gfill)"/>
            <path d="M 8 9 C 10 11 14 13 16 15" fill="none"/>
        """,
    },
    "artcraft-launcher": {
        "hue": "Brushed Slate (Neutral)",
        "top": "#6b7686",
        "bot": "#434c5a",
        "scale": 2.55,
        "glyph": """
            <circle cx="12" cy="12" r="6" fill="var(--gfill)"/>
            <polygon points="10.5 9 15.5 12 10.5 15" fill="none"/>
        """,
    },
}

# Ceramic Folders: unified folder silhouette with subtle embossed glyph per folder
PLACES = {
    "folder": ("#5ba4ff", "#2e78e6", ""),
    "folder-open": ("#5ba4ff", "#2e78e6", ""),
    "inode-directory": ("#5ba4ff", "#2e78e6", ""),
    "folder-home": (
        "#5ba4ff",
        "#2e78e6",
        '<path d="M 6 12 L 12 6.8 L 18 12"/><path d="M 8 10.6 V 17.2 H 16 V 10.6"/>',
    ),
    "user-home": (
        "#5ba4ff",
        "#2e78e6",
        '<path d="M 6 12 L 12 6.8 L 18 12"/><path d="M 8 10.6 V 17.2 H 16 V 10.6"/>',
    ),
    "folder-code": (
        "#7a68f0",
        "#4c37c0",
        '<polyline points="8.8 9 5.5 12 8.8 15"/><polyline points="15.2 9 18.5 12 15.2 15"/><line x1="13" y1="8" x2="11" y2="16"/>',
    ),
    "folder-documents": (
        "#5ba4ff",
        "#2e78e6",
        '<line x1="7.5" y1="9.5" x2="16.5" y2="9.5"/><line x1="7.5" y1="12.5" x2="16.5" y2="12.5"/><line x1="7.5" y1="15.5" x2="13.5" y2="15.5"/>',
    ),
    "folder-downloads": (
        "#2db37a",
        "#157a4e",
        '<line x1="12" y1="7" x2="12" y2="15"/><polyline points="8.5 11.8 12 15.3 15.5 11.8"/><line x1="7" y1="17.5" x2="17" y2="17.5"/>',
    ),
    "folder-desktop": (
        "#5ba4ff",
        "#2e78e6",
        '<rect x="6.5" y="7.5" width="11" height="8" rx="1.2"/><line x1="9" y1="17.5" x2="15" y2="17.5"/>',
    ),
    "user-desktop": (
        "#5ba4ff",
        "#2e78e6",
        '<rect x="6.5" y="7.5" width="11" height="8" rx="1.2"/><line x1="9" y1="17.5" x2="15" y2="17.5"/>',
    ),
    "folder-music": (
        "#7a68f0",
        "#4c37c0",
        '<path d="M 10 15.5 V 8.5 L 16 7.5 V 14.5"/><circle cx="8.5" cy="15.5" r="1.5"/><circle cx="14.5" cy="14.5" r="1.5"/>',
    ),
    "folder-pictures": (
        "#1fb5c4",
        "#0e7f8c",
        '<rect x="6.5" y="7.5" width="11" height="9" rx="1.2"/><polyline points="7.5 15 10.5 11.8 13 14.2 14.8 12.6 16.5 15"/>',
    ),
    "folder-videos": (
        "#d2558c",
        "#962a5a",
        '<polygon points="9.5 8.5 16.5 12 9.5 15.5"/>',
    ),
    "folder-publicshare": (
        "#5ba4ff",
        "#2e78e6",
        '<circle cx="12" cy="10" r="2"/><path d="M 8 16.5 C 8 14.3 9.8 13 12 13 C 14.2 13 16 14.3 16 16.5"/>',
    ),
    "folder-templates": (
        "#6b7686",
        "#434c5a",
        '<rect x="7.5" y="7.5" width="9" height="9" rx="1" stroke-dasharray="2 1.5"/>',
    ),
    "user-trash": (
        "#6b7686",
        "#434c5a",
        '<line x1="7.5" y1="8.5" x2="16.5" y2="8.5"/><path d="M 9 8.5 V 16.5 H 15 V 8.5"/>',
    ),
    "user-trash-full": (
        "#f2694b",
        "#c23a22",
        '<line x1="7.5" y1="8.5" x2="16.5" y2="8.5"/><path d="M 9 8.5 V 16.5 H 15 V 8.5"/><line x1="11" y1="11" x2="11" y2="14.5"/><line x1="13" y1="11" x2="13" y2="14.5"/>',
    ),
}

# Tier 2: Beonux Symbols (`16/symbolic/` @ 1.25px, `24/symbolic/` @ 1.5px, `currentColor`)
SYMBOLICS = {
    "network-wireless-symbolic": """
        <path d="M 4 9.5 C 8.5 5.5 15.5 5.5 20 9.5"/>
        <path d="M 7 12.8 C 9.8 10.2 14.2 10.2 17 12.8"/>
        <path d="M 10 16 C 11.2 15 12.8 15 14 16"/>
        <circle cx="12" cy="18.6" r="0.9" fill="currentColor" stroke="none"/>
    """,
    "bluetooth-symbolic": """
        <polyline points="7.5 8 16.5 16 12 20 12 4 16.5 8 7.5 16"/>
    """,
    "power-profile-symbolic": """
        <path d="M 4.5 15.5 A 7.8 7.8 0 1 1 19.5 15.5"/>
        <line x1="12" y1="14.5" x2="16.2" y2="9.8"/>
        <circle cx="12" cy="14.5" r="1.2"/>
    """,
    "audio-volume-symbolic": """
        <polygon points="4.5 9.5 8.5 9.5 13 5.5 13 18.5 8.5 14.5 4.5 14.5"/>
        <path d="M 16.2 9.2 C 17.6 10.7 17.6 13.3 16.2 14.8"/>
        <path d="M 18.6 7 C 21.1 9.8 21.1 14.2 18.6 17"/>
    """,
    "security-alert-symbolic": """
        <path d="M 12 3.5 L 18.5 6.2 V 11.6 C 18.5 15.7 15.7 19 12 20.5 C 8.3 19 5.5 15.7 5.5 11.6 V 6.2 Z"/>
        <line x1="12" y1="8.8" x2="12" y2="13"/>
        <circle cx="12" cy="15.8" r="0.8" fill="currentColor" stroke="none"/>
    """,
    "appearance-symbolic": """
        <circle cx="12" cy="12" r="7.5"/>
        <path d="M 12 4.5 A 7.5 7.5 0 0 1 12 19.5 Z" fill="currentColor" stroke="none"/>
    """,
    "folder-symbolic": """
        <path d="M 3.5 7.5 C 3.5 6.4 4.4 5.5 5.5 5.5 H 9.2 L 11 7.5 H 18.5 C 19.6 7.5 20.5 8.4 20.5 9.5 V 17.5 C 20.5 18.6 19.6 19.5 18.5 19.5 H 5.5 C 4.4 19.5 3.5 18.6 3.5 17.5 Z"/>
    """,
    "folder-home-symbolic": """
        <path d="M 4.5 11 L 12 4.5 L 19.5 11"/>
        <path d="M 6.5 9.8 V 18.5 C 6.5 19.1 7 19.5 7.5 19.5 H 16.5 C 17 19.5 17.5 19.1 17.5 18.5 V 9.8"/>
    """,
    "folder-code-symbolic": """
        <polyline points="8.5 8 4.5 12 8.5 16"/>
        <polyline points="15.5 8 19.5 12 15.5 16"/>
        <line x1="13.5" y1="6.5" x2="10.5" y2="17.5"/>
    """,
    "folder-documents-symbolic": """
        <path d="M 6.5 4 H 13.5 L 17.5 8 V 19 C 17.5 19.6 17 20 16.5 20 H 6.5 C 5.9 20 5.5 19.6 5.5 19 V 5 C 5.5 4.4 5.9 4 6.5 4 Z"/>
        <polyline points="13.5 4 13.5 8 17.5 8"/>
        <line x1="8.5" y1="12" x2="14.5" y2="12"/>
        <line x1="8.5" y1="15.5" x2="13" y2="15.5"/>
    """,
    "folder-downloads-symbolic": """
        <line x1="12" y1="4.5" x2="12" y2="15.5"/>
        <polyline points="7.8 11.5 12 15.7 16.2 11.5"/>
        <path d="M 5 17.5 V 18.5 C 5 19.1 5.4 19.5 6 19.5 H 18 C 18.6 19.5 19 19.1 19 18.5 V 17.5"/>
    """,
    "folder-desktop-symbolic": """
        <rect x="3.5" y="5" width="17" height="11" rx="1.5"/>
        <line x1="8" y1="19" x2="16" y2="19"/>
    """,
    "folder-music-symbolic": """
        <path d="M 9 16.5 V 7.5 L 18 6 V 15"/>
        <circle cx="7" cy="16.5" r="2"/>
        <circle cx="16" cy="15" r="2"/>
    """,
    "folder-pictures-symbolic": """
        <rect x="3.5" y="5" width="17" height="14" rx="2"/>
        <circle cx="8.5" cy="9.5" r="1.4"/>
        <polyline points="4.5 17 9.5 12 13 15 15.5 13 19.5 17"/>
    """,
    "folder-videos-symbolic": """
        <rect x="3.5" y="5.5" width="17" height="13" rx="2"/>
        <polygon points="10 9.2 15.5 12 10 14.8"/>
    """,
    "user-trash-symbolic": """
        <line x1="5" y1="7" x2="19" y2="7"/>
        <path d="M 7 7 V 18.5 C 7 19.3 7.7 20 8.5 20 H 15.5 C 16.3 20 17 19.3 17 18.5 V 7"/>
        <path d="M 9.5 7 V 5 C 9.5 4.4 9.9 4 10.5 4 H 13.5 C 14.1 4 14.5 4.4 14.5 5 V 7"/>
    """,
    "battery-full-symbolic": """
        <rect x="3" y="7" width="16" height="10" rx="2"/>
        <line x1="21" y1="10" x2="21" y2="14"/>
        <rect x="5.5" y="9.5" width="11" height="5" rx="0.8" fill="currentColor" stroke="none"/>
    """,
    "battery-good-symbolic": """
        <rect x="3" y="7" width="16" height="10" rx="2"/>
        <line x1="21" y1="10" x2="21" y2="14"/>
        <rect x="5.5" y="9.5" width="7.5" height="5" rx="0.8" fill="currentColor" stroke="none"/>
    """,
    "battery-low-symbolic": """
        <rect x="3" y="7" width="16" height="10" rx="2"/>
        <line x1="21" y1="10" x2="21" y2="14"/>
        <rect x="5.5" y="9.5" width="3.5" height="5" rx="0.8" fill="currentColor" stroke="none"/>
    """,
    "audio-volume-muted-symbolic": """
        <polygon points="4.5 9.5 8.5 9.5 13 5.5 13 18.5 8.5 14.5 4.5 14.5"/>
        <line x1="16.5" y1="9.5" x2="20.5" y2="14.5"/>
        <line x1="20.5" y1="9.5" x2="16.5" y2="14.5"/>
    """,
    "display-brightness-symbolic": """
        <circle cx="12" cy="12" r="4"/>
        <line x1="12" y1="3.5" x2="12" y2="5.5"/>
        <line x1="12" y1="18.5" x2="12" y2="20.5"/>
        <line x1="3.5" y1="12" x2="5.5" y2="12"/>
        <line x1="18.5" y1="12" x2="20.5" y2="12"/>
        <line x1="6" y1="6" x2="7.5" y2="7.5"/>
        <line x1="16.5" y1="16.5" x2="18" y2="18"/>
        <line x1="6" y1="18" x2="7.5" y2="16.5"/>
        <line x1="16.5" y1="7.5" x2="18" y2="6"/>
    """,
    "system-lock-screen-symbolic": """
        <rect x="5.5" y="10.5" width="13" height="9.5" rx="2"/>
        <path d="M 8.5 10.5 V 7.5 C 8.5 5.6 10.1 4 12 4 C 13.9 4 15.5 5.6 15.5 7.5 V 10.5"/>
    """,
    "system-shutdown-symbolic": """
        <line x1="12" y1="4" x2="12" y2="11"/>
        <path d="M 7.2 6.8 A 7.5 7.5 0 1 0 16.8 6.8"/>
    """,
    "system-reboot-symbolic": """
        <path d="M 18.5 12 A 6.5 6.5 0 1 1 16.6 7.4"/>
        <polyline points="17 4 17.5 7.8 13.7 8.3"/>
    """,
    "system-search-symbolic": """
        <circle cx="10.5" cy="10.5" r="6"/>
        <line x1="15" y1="15" x2="19.5" y2="19.5"/>
    """,
    "preferences-system-symbolic": """
        <circle cx="12" cy="12" r="3"/>
        <circle cx="12" cy="12" r="7.5" stroke-dasharray="2.5 2.2"/>
    """,
    "software-update-available-symbolic": """
        <path d="M 12 4 L 18.5 7.5 V 13 C 18.5 16.8 15.6 19.6 12 20.5 C 8.4 19.6 5.5 16.8 5.5 13 V 7.5 Z"/>
        <polyline points="9 12.5 12 9.5 15 12.5"/>
        <line x1="12" y1="9.5" x2="12" y2="15.5"/>
    """,
    "emblem-ok-symbolic": """
        <circle cx="12" cy="12" r="8.5"/>
        <polyline points="8.5 12.2 11 14.8 15.8 9.5"/>
    """,
    "dialog-warning-symbolic": """
        <polygon points="12 4 20.5 19 3.5 19"/>
        <line x1="12" y1="9.5" x2="12" y2="14"/>
        <circle cx="12" cy="16.8" r="0.8" fill="currentColor" stroke="none"/>
    """,
    "dialog-error-symbolic": """
        <circle cx="12" cy="12" r="8.5"/>
        <line x1="9" y1="9" x2="15" y2="15"/>
        <line x1="15" y1="9" x2="9" y2="15"/>
    """,
    "media-playback-start-symbolic": """
        <polygon points="8 6 18 12 8 18"/>
    """,
    "media-playback-pause-symbolic": """
        <line x1="9" y1="6.5" x2="9" y2="17.5"/>
        <line x1="15" y1="6.5" x2="15" y2="17.5"/>
    """,
    "media-skip-forward-symbolic": """
        <polygon points="5.5 7 13.5 12 5.5 17"/>
        <line x1="17" y1="7" x2="17" y2="17"/>
    """,
    "media-skip-backward-symbolic": """
        <polygon points="18.5 7 10.5 12 18.5 17"/>
        <line x1="7" y1="7" x2="7" y2="17"/>
    """,
    "utilities-terminal-symbolic": """
        <rect x="3.5" y="5" width="17" height="14" rx="2"/>
        <polyline points="7.5 9.5 10.5 12 7.5 14.5"/>
        <line x1="12.5" y1="14.5" x2="16" y2="14.5"/>
    """,
    "edit-copy-symbolic": """
        <rect x="8.5" y="8.5" width="10.5" height="11.5" rx="1.5"/>
        <path d="M 15 8.5 V 5.5 C 15 4.7 14.3 4 13.5 4 H 6.5 C 5.7 4 5 4.7 5 5.5 V 14.5 C 5 15.3 5.7 16 6.5 16 H 8.5"/>
    """,
    "view-refresh-symbolic": """
        <path d="M 18.5 12 A 6.5 6.5 0 1 1 16.6 7.4"/>
        <polyline points="17 4 17.5 7.8 13.7 8.3"/>
    """,
    "window-close-symbolic": """
        <line x1="6.5" y1="6.5" x2="17.5" y2="17.5"/>
        <line x1="17.5" y1="6.5" x2="6.5" y2="17.5"/>
    """,
    "list-add-symbolic": """
        <line x1="12" y1="5" x2="12" y2="19"/>
        <line x1="5" y1="12" x2="19" y2="12"/>
    """,
    "list-remove-symbolic": """
        <line x1="5" y1="12" x2="19" y2="12"/>
    """,
    "go-previous-symbolic": """
        <polyline points="14.5 6 8.5 12 14.5 18"/>
    """,
    "go-next-symbolic": """
        <polyline points="9.5 6 15.5 12 9.5 18"/>
    """,
    "go-up-symbolic": """
        <polyline points="6 14.5 12 8.5 18 14.5"/>
    """,
    "go-down-symbolic": """
        <polyline points="6 9.5 12 15.5 18 9.5"/>
    """,
    "notifications-symbolic": """
        <path d="M 6.5 15.5 V 10.5 C 6.5 7.5 8.9 5 12 5 C 15.1 5 17.5 7.5 17.5 10.5 V 15.5 L 19 17.5 H 5 Z"/>
        <path d="M 10 17.5 C 10 18.6 10.9 19.5 12 19.5 C 13.1 19.5 14 18.6 14 17.5"/>
    """,
    "avatar-default-symbolic": """
        <circle cx="12" cy="8.5" r="3.5"/>
        <path d="M 5.5 19.5 C 5.5 16.2 8.4 14 12 14 C 15.6 14 18.5 16.2 18.5 19.5"/>
    """,
    "eye-open-symbolic": """
        <path d="M 3.5 12 C 5.8 7.8 8.7 6 12 6 C 15.3 6 18.2 7.8 20.5 12 C 18.2 16.2 15.3 18 12 18 C 8.7 18 5.8 16.2 3.5 12 Z"/>
        <circle cx="12" cy="12" r="2.6"/>
    """,
    "starred-symbolic": """
        <polygon points="12 4.5 14.3 9.4 19.6 10.1 15.8 13.8 16.7 19.1 12 16.6 7.3 19.1 8.2 13.8 4.4 10.1 9.7 9.4"/>
    """,
    "network-wired-symbolic": """
        <rect x="4.5" y="4.5" width="15" height="11" rx="1.5"/>
        <line x1="12" y1="15.5" x2="12" y2="19.5"/>
        <line x1="7.5" y1="19.5" x2="16.5" y2="19.5"/>
    """,
    "input-keyboard-symbolic": """
        <rect x="3" y="6.5" width="18" height="11" rx="2"/>
        <line x1="6.5" y1="10" x2="8.5" y2="10"/>
        <line x1="11" y1="10" x2="13" y2="10"/>
        <line x1="15.5" y1="10" x2="17.5" y2="10"/>
        <line x1="8" y1="14" x2="16" y2="14"/>
    """,
}


def render_app_icon(name: str, spec: dict, mode: str = "ceramic", size: int = 128) -> str:
    """Render a glazed Ceramic or Mono application SVG icon at `size` pixels."""
    if mode == "ceramic":
        top, bot = spec["top"], spec["bot"]
        glyph_col = "#ffffff"
        glyph_fill = "rgba(255,255,255,0.20)"
        rim_top, rim_bot = "rgba(255,255,255,0.24)", "rgba(0,0,0,0.26)"
        sheen_op = "0.13"
    elif mode == "mono-dark":
        top, bot = "#242832", "#13151c"
        glyph_col = "#eef1f6"
        glyph_fill = "rgba(238,241,246,0.14)"
        rim_top, rim_bot = "rgba(255,255,255,0.16)", "rgba(0,0,0,0.32)"
        sheen_op = "0.09"
    else:
        top, bot = "#ffffff", "#eceef2"
        glyph_col = "#1c1f26"
        glyph_fill = "rgba(28,31,38,0.10)"
        rim_top, rim_bot = "rgba(255,255,255,0.96)", "rgba(0,0,0,0.11)"
        sheen_op = "0.05"

    # Hand-tuned stroke weight & scale per target size (prevents 16px/24px mush!)
    if size <= 16:
        stroke_w = 2.25
        g_scale = 2.90
        shadow_filter = ""
        g_shadow = ""
    elif size <= 24:
        stroke_w = 1.95
        g_scale = 2.75
        shadow_filter = ""
        g_shadow = ""
    else:
        stroke_w = 1.65
        g_scale = spec["scale"]
        shadow_filter = f' filter="url(#ts-{mode}-{name})"'
        g_shadow = f' filter="url(#gs-{mode}-{name})"'

    tx = 64.0 - 12.0 * g_scale
    ty = 64.0 - 12.0 * g_scale
    glyph_body = spec["glyph"].strip().replace("var(--gfill)", glyph_fill)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="{size}" height="{size}">
  <defs>
    <linearGradient id="bg-{mode}-{name}-{size}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{top}"/>
      <stop offset="100%" stop-color="{bot}"/>
    </linearGradient>
    <radialGradient id="sh-{mode}-{name}-{size}" cx="50%" cy="18%" r="55%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="{sheen_op}"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rm-{mode}-{name}-{size}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{rim_top}"/>
      <stop offset="35%" stop-color="rgba(255,255,255,0.03)"/>
      <stop offset="100%" stop-color="{rim_bot}"/>
    </linearGradient>
    <filter id="ts-{mode}-{name}" x="-12%" y="-10%" width="124%" height="128%">
      <feDropShadow dx="0" dy="3.5" stdDeviation="3.5" flood-color="#000000" flood-opacity="0.28"/>
    </filter>
    <filter id="gs-{mode}-{name}" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="0" dy="1.0" stdDeviation="1.0" flood-color="#000000" flood-opacity="0.22"/>
    </filter>
  </defs>
  <path d="{SQUIRCLE_128}" fill="url(#bg-{mode}-{name}-{size})"{shadow_filter}/>
  <path d="{SQUIRCLE_128}" fill="url(#sh-{mode}-{name}-{size})"/>
  <path d="{SQUIRCLE_INNER_128}" fill="none" stroke="url(#rm-{mode}-{name}-{size})" stroke-width="1.4"/>
  <g transform="translate({tx:.2f} {ty:.2f}) scale({g_scale:.2f})" color="{glyph_col}" stroke="{glyph_col}" stroke-width="{stroke_w}" stroke-linecap="round" stroke-linejoin="round"{g_shadow}>
    {glyph_body}
  </g>
</svg>
"""


def render_place_icon(name: str, top: str, bot: str, glyph: str, size: int = 128) -> str:
    """Render a Ceramic folder/place SVG icon with optional embossed glyph."""
    emboss = ""
    if glyph:
        emboss = f"""
  <g transform="translate(40 50) scale(2.0)" fill="none" stroke="rgba(255,255,255,0.82)" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    {glyph}
  </g>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="{size}" height="{size}">
  <defs>
    <linearGradient id="pf-{name}-{size}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{top}"/>
      <stop offset="100%" stop-color="{bot}"/>
    </linearGradient>
    <radialGradient id="ps-{name}-{size}" cx="50%" cy="22%" r="60%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <filter id="pfs-{name}" x="-10%" y="-10%" width="120%" height="126%">
      <feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000000" flood-opacity="0.24"/>
    </filter>
  </defs>
  <g filter="url(#pfs-{name})">
    <path d="M 14 32 C 14 25 20 20 27 20 H 50 L 60 32 H 101 C 108 32 114 38 114 45 V 96 C 114 103 108 109 101 109 H 27 C 20 109 14 103 14 96 Z" fill="{bot}"/>
    <path d="M 14 44 C 14 38 18 34 24 34 H 104 C 110 34 114 38 114 44 V 96 C 114 103 108 109 101 109 H 27 C 20 109 14 103 14 96 Z" fill="url(#pf-{name}-{size})"/>
    <path d="M 14 44 C 14 38 18 34 24 34 H 104 C 110 34 114 38 114 44 V 96 C 114 103 108 109 101 109 H 27 C 20 109 14 103 14 96 Z" fill="url(#ps-{name}-{size})"/>
    <line x1="20" y1="35.5" x2="108" y2="35.5" stroke="#ffffff" stroke-opacity="0.34" stroke-width="1.4" stroke-linecap="round"/>
  </g>{emboss}
</svg>
"""


def render_symbolic(glyph: str, size: int, stroke_w: float) -> str:
    """Render a monochrome symbolic SVG icon sized for UI toolbars and sidebars."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{size}" height="{size}">
  <g fill="none" stroke="currentColor" stroke-width="{stroke_w}" stroke-linecap="round" stroke-linejoin="round">
    {glyph.strip()}
  </g>
</svg>
"""


def write_theme(out_root: str, theme_name: str, mode: str):
    """Write a complete FreeDesktop icon theme tree and `index.theme` under `out_root`."""
    theme_dir = os.path.join(out_root, theme_name)
    dirs = [
        os.path.join(theme_dir, "scalable", "apps"),
        os.path.join(theme_dir, "16", "apps"),
        os.path.join(theme_dir, "24", "apps"),
        os.path.join(theme_dir, "scalable", "places"),
        os.path.join(theme_dir, "16", "symbolic"),
        os.path.join(theme_dir, "24", "symbolic"),
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)

    index = f"""[Icon Theme]
Name={theme_name}
Comment=Beonux Ceramic & Beonux Symbols ({mode})
Inherits=Papirus,Adwaita,hicolor
Directories=scalable/apps,16/apps,24/apps,scalable/places,16/symbolic,24/symbolic

[scalable/apps]
Context=Applications
Size=128
MinSize=32
MaxSize=512
Type=Scalable

[16/apps]
Context=Applications
Size=16
Type=Fixed

[24/apps]
Context=Applications
Size=24
Type=Fixed

[scalable/places]
Context=Places
Size=128
MinSize=16
MaxSize=512
Type=Scalable

[16/symbolic]
Context=Status
Size=16
Type=Fixed

[24/symbolic]
Context=Status
Size=24
Type=Fixed
"""
    with open(os.path.join(theme_dir, "index.theme"), "w", encoding="utf-8") as f:
        f.write(index)

    for name, spec in APPS.items():
        with open(os.path.join(theme_dir, "scalable", "apps", f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render_app_icon(name, spec, mode=mode, size=128))
        with open(os.path.join(theme_dir, "16", "apps", f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render_app_icon(name, spec, mode=mode, size=16))
        with open(os.path.join(theme_dir, "24", "apps", f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render_app_icon(name, spec, mode=mode, size=24))
        if name.endswith("craft") or name == "artcraft-launcher":
            for alias in (f"ai.storyteller.{name}", f"ai.storyteller.{name}.nightly"):
                with open(os.path.join(theme_dir, "scalable", "apps", f"{alias}.svg"), "w", encoding="utf-8") as f:
                    f.write(render_app_icon(alias, spec, mode=mode, size=128))
                with open(os.path.join(theme_dir, "16", "apps", f"{alias}.svg"), "w", encoding="utf-8") as f:
                    f.write(render_app_icon(alias, spec, mode=mode, size=16))
                with open(os.path.join(theme_dir, "24", "apps", f"{alias}.svg"), "w", encoding="utf-8") as f:
                    f.write(render_app_icon(alias, spec, mode=mode, size=24))

    for name, (top, bot, glyph) in PLACES.items():
        with open(os.path.join(theme_dir, "scalable", "places", f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render_place_icon(name, top, bot, glyph, size=128))

    for name, glyph in SYMBOLICS.items():
        with open(os.path.join(theme_dir, "16", "symbolic", f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render_symbolic(glyph, 16, 1.25))
        with open(os.path.join(theme_dir, "24", "symbolic", f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render_symbolic(glyph, 24, 1.50))


def main():
    """CLI entry point that generates the Ceramic, Mono Dark, and Mono Light themes."""
    out_root = sys.argv[1] if len(sys.argv) > 1 else "mkosi.extra/usr/share/icons"
    write_theme(out_root, "Beonux", "ceramic")
    write_theme(out_root, "Beonux-Mono", "mono-dark")
    write_theme(out_root, "Beonux-Mono-Light", "mono-light")
    print(f"[icons] Generated Beonux v3 (Bezier squircle, glazed ceramic, 16/24/128px, places & symbols) in {out_root}")


if __name__ == "__main__":
    main()
