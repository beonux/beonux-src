# Beonux Design System Specification

**Beonux Ceramic & Beonux Symbols: a disciplined, two-tier visual system for `niri`, `dux-shell` (DMS), `dux-greeter`, `kitty`, and GTK4/Qt6.**

---

## 1. Naming, Licensing & Identity

- **Icon System Name:** **Beonux Symbols** (monoline symbolic icons) and **Beonux Ceramic** (dimensional app icons). All artwork is 100% original and MIT-licenced.
- **Typography:** [**Beonux Sans**](TYPOGRAPHY.md) for editorial headings (tracking `-0.02em`), **Beonux Sans** for UI chrome (`10.5pt`, tabular numerals in the bar), and **JetBrainsMono Nerd Font** for terminals and editors.
- **Window Chrome:** `niri` runs with `prefer-no-csd`. Beonux never copies macOS traffic-light buttons; window focus is communicated through a clean `1.5px` translucent focus ring, `14px` corners, and soft elevation shadows.

---

## 2. Concentric Radius Rule

Every nested surface obeys exact geometric concentricity:

```text
R_outer = R_inner + padding
```

| Container | Padding | Inner Radius | Outer Radius |
| :--- | :--- | :--- | :--- |
| Control Center card | `12px` | `12px` (tiles) | `24px` |
| Floating Dock | `8px` | `11px` (44px superellipse icons) | `19px` |
| Window (`niri`) | `10px` | `14px` (window corner) | `24px` (screen inset feel) |

---

## 3. Two-Tier Icon Architecture

### Tier 1: Beonux Ceramic App Icons (`scalable/apps/`, `24/apps/`, `16/apps/`)
- **Shape:** Smooth 4-cubic-Bézier continuous-curvature squircle (exponent ~5, smooth at 512px and 4K+, 10px baked shadow margin).
- **Default Material (Ceramic):** Distinct 30°-spaced hue per application, `+12%` top vertical gradient, top radial glazed sheen (`13%` white), `1px` top inner specular highlight, translucent glazed glyph fills (`20%` white), and baked SVG elevation drop shadow.
- **Size-Tuned Variants:** Dedicated `16/apps/` (`2.25px` grid stroke) and `24/apps/` (`1.95px` grid stroke) prevent thin-stroke mush in launchers, alt-tab, and notifications.
- **30°-Spaced Ceramic Colour Wheel (for core apps & third-party plating):**
  - Neutral Dark: `#2a303c -> #14171f` (`kitty`)
  - Brushed Silver-Titanium: `#7d8696 -> #525a68` (`beonux-ctl`)
  - Graphite-Teal (188° dark): `#2d6068 -> #183b41` (`beonux-hardware`)
  - Cobalt Blue (216°): `#2e78e6 -> #1852b0` (`yazi`)
  - Glacial Cyan (190°): `#169db2 -> #0c6d7d` (`beonux-updates`)
  - Emerald Jade (153°): `#209c64 -> #126b42` (`beonux-security`)
  - Warm Amber-Gold (41°): `#e0a11b -> #ad730a` (`beonux-power`)
  - Terracotta Coral-Red (9°): `#df533c -> #ab301e` (`beonux-apps`)
  - Rose Magenta (336°): `#c9447a -> #8e2550` (`beonux-dotfiles`)
  - Royal Indigo-Violet (250°): `#6d56e8 -> #4732b5` (`helix`)
- **Places & Folders (`scalable/places/`):** Unified glazed ceramic folder silhouette with embossed translucent glyphs (`folder`, `folder-home`, `folder-code`, `folder-documents`, `folder-downloads`) plus matching `-symbolic.svg` sidebar icons.
- **Optional Mode (Tinted / Mono):** `Beonux-Mono` and `Beonux-Mono-Light` remain available as opt-in themes.
- **Third-Party Coverage:** `index.theme` inherits from `Papirus,Adwaita,hicolor`.

### Tier 2: Beonux Symbols (`16/symbolic/`, `24/symbolic/`)
- Single-colour `-symbolic.svg` files using `currentColor` for the top bar, Control Center, menus, and file rows.
- **Optical Keylines (24-unit grid):** Circle `20×20`, Square `18×18`, Portrait `16×20`, Landscape `20×16`.
- **Size-Specific Pixel-Snapped Strokes:** `1.25px` at `16px`, `1.5px` at `24px`, scaled proportionally for `48px+`.

---

## 4. Shell, Glass, Colour & Motion

- **Top Bar:** Symbolic icons only (`Wi-Fi`, `Bluetooth`, `Power Mode`, `Volume`) + clock as the sole text. **Quiet when healthy:** security status (`dm-verity` / Secure Boot) stays invisible when verified and surfaces an amber or red shield symbol only on failure.
- **Control Center:** No redundant title heading. Clear binary tiles: **On** = accent fill + white glyph; **Off** = neutral translucent grey. Secondary lines show real user state (`Studio-5G`, `AirPods Pro`, `Balanced`), never raw daemon/hardware strings. Non-toggles (A/B slot info) live in System Status / About.
- **Dock:** Exclusive-zone (never overlaps tiled windows or Control Center) with heavy frosting (`blur(40px) saturate(180%)`, 70% surface tint). Where a compositor does not blur behind layer-shell surfaces, DMS/Quickshell renders a pre-blurred copy of the active wallpaper under panels.
- **Colour Restraint:** Wallpaper-derived theming (`matugen`) is restricted to the **accent colour only**. Neutrals and semantic status colours (green, amber, red) remain fixed, with a value per theme: at least 6.0:1 on cards in both (AA; AAA for every status colour in Dusk).
- **Spring Motion (`niri`):** Critically damped (`damping-ratio=1.0`) workspace and horizontal column switches; brisk under-damped (`damping-ratio=0.85`, `stiffness=700`) window open/close; zero bounce on system UI.
- **Accessibility (First-Class Settings):** `reduce_transparency`, `increase_contrast`, and `reduce_motion` are exposed as first-class tokens in `/usr/share/beonux/theme/tokens.json` and wired into `dux-shell` and `niri`.

---

## 5. Palette: Dusk and Porcelain

The palette comes from layered sheets lit along their edges, at two times of day. The full token set, contrast figures and component previews live in the beonux Design System artifact; `mkosi.extra/usr/share/beonux/theme/tokens.json` ships the values the desktop reads.

| Role | Dusk (dark, primary) | Porcelain (light) |
| :--- | :--- | :--- |
| Page / card | `#0D0D18` / `#16172A` | `#F2ECE3` / `#FBF8F3` |
| Glass panel | `rgba(22, 21, 35, 0.70)` | `rgba(250, 246, 240, 0.72)` |
| Rim (outline) | `rgba(168, 172, 230, 0.16)` | `rgba(74, 58, 46, 0.12)` |
| Rim light (top edge) | `rgba(169, 174, 234, 0.45)` | `rgba(255, 251, 244, 0.95)` |
| Text primary / secondary | `#F1F0F8` / `#A6A6C2` | `#2A2320` / `#695C53` |
| Accent / accent fill | `#9CA2FF` / `#5357C6` | `#4A4EB0` / `#4A4EB0` |
| Success / warning / danger | `#5AD08F` / `#F2B451` / `#FF7A6B` | `#1E7442` / `#935600` / `#B8261C` |

- **Light along the edge:** every raised surface (glass panels, tiles, headerbars) carries a 1px lit top edge (`rim_light`, CSS `inset 0 1px 0`) over its rim outline. Shadows are tinted: indigo-black in Dusk, warm umber in Porcelain.
- **Contrast on cards:** text primary 15.6:1 / 14.6:1, text secondary 7.4:1 / 6.1:1, accent 7.6:1 / 6.6:1, white on accent fill 5.9:1 / 7.0:1, status colours 6.0:1 or more.
- **Our own values:** the first palette used another platform's system colours (`#0a84ff`, `#30d158`, `#ff9f0a`, `#ff453a`) and GitHub's Primer terminal and prompt colours. All are replaced.

## 6. Wallpaper contrast

`scripts/generate-wallpapers.py` renders the Dusk and Porcelain wallpapers. The design system's rule for every wallpaper: blurred at 64px (at 3840 wide) and covered by the glass panel, the worst pixel must still give text primary 7:1. The shipped 4K renders measure 13.2:1 (Dusk) and 11.7:1 (Porcelain) at the worst pixel.
