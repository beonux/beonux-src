.pragma library

function palette(light, contrast) {
    const mode = light ? "light" : "dark";
    const p = tokens[mode];
    const ink = contrast ? (light ? "#000000" : "#FFFFFF") : p.text_primary;
    const semantics = tokens.color_policy.fixed_semantics;
    return {
        name: p.name, primary: p.accent, primaryText: p.surface_page,
        secondary: p.accent, surfaceTint: p.accent, info: p.accent,
        inversePrimary: tokens[light ? "dark" : "light"].accent,
        background: p.surface_page, backgroundText: ink,
        surface: p.surface_card, surfaceText: ink,
        surfaceVariant: p.surface_raised, surfaceVariantText: contrast ? ink : p.text_secondary,
        surfaceContainerLowest: p.surface_page, surfaceContainerLow: p.surface_card,
        surfaceContainer: p.surface_card, surfaceContainerHigh: p.surface_raised,
        surfaceContainerHighest: p.surface_raised, outline: contrast ? ink : p.text_tertiary,
        success: semantics.success[mode], warning: semantics.warning[mode],
        error: semantics.danger[mode]
    };
}

function label(value) {
    if (typeof value !== "string") return value;
    return value.replace(/\b(?:Dux Modular Shell|Dank Material Shell|DankMaterialShell|DMS|Dux Shell)\b/g, "beonux")
        .replace(/\b(?:DankBar|DBar)\b/g, "Bar")
        .replace(/\b(?:DankDash|DDash)\b/g, "Overview")
        .replace(/\bControl Center\b/g, "Control centre");
}

var tokens = {
  "name": "Beonux Ceramic & Beonux Symbols",
  "version": "2.0.0",
  "typography": {
    "brand": "Beonux Edition",
    "display": "Beonux Sans",
    "ui_sans": "Beonux Sans",
    "mono": "JetBrains Mono",
    "display_tracking_em": -0.02,
    "ui_size_pt": 10.5,
    "mono_size_pt": 12.5
  },
  "geometry": {
    "concentric_rule": "R_outer = R_inner + padding",
    "window_radius_px": 14,
    "control_center_padding_px": 12,
    "control_center_tile_radius_px": 12,
    "control_center_outer_radius_px": 24,
    "dock_padding_px": 8,
    "dock_icon_radius_px": 11,
    "dock_outer_radius_px": 19,
    "dock_blur_px": 40,
    "dock_saturate_pct": 180
  },
  "color_policy": {
    "matugen_scope": "accent_only",
    "fixed_neutrals": true,
    "fixed_semantics": {
      "success": {
        "dark": "#5AD08F",
        "light": "#1E7442"
      },
      "warning": {
        "dark": "#F2B451",
        "light": "#935600"
      },
      "danger": {
        "dark": "#FF7A6B",
        "light": "#B8261C"
      }
    }
  },
  "accessibility": {
    "reduce_transparency": false,
    "increase_contrast": false,
    "reduce_motion": false
  },
  "icon_themes": {
    "dark": "beonux-dark",
    "light": "beonux"
  },
  "dark": {
    "name": "Dusk",
    "wallpaper": "/usr/share/beonux/wallpapers/beonux-dark.png",
    "surface_page": "#0D0D18",
    "surface_card": "#16172A",
    "surface_raised": "#1F2036",
    "surface_glass": "rgba(22, 21, 35, 0.70)",
    "surface_elevated": "rgba(30, 32, 54, 0.78)",
    "glass_dock": "rgba(20, 19, 32, 0.62)",
    "rim_border": "rgba(168, 172, 230, 0.16)",
    "rim_light": "rgba(169, 174, 234, 0.45)",
    "text_primary": "#F1F0F8",
    "text_secondary": "#A6A6C2",
    "text_tertiary": "#76779A",
    "accent": "#9CA2FF",
    "accent_fill": "#5357C6"
  },
  "light": {
    "name": "Porcelain",
    "wallpaper": "/usr/share/beonux/wallpapers/beonux-light.png",
    "surface_page": "#F2ECE3",
    "surface_card": "#FBF8F3",
    "surface_raised": "#FFFFFF",
    "surface_glass": "rgba(250, 246, 240, 0.72)",
    "surface_elevated": "rgba(253, 251, 247, 0.84)",
    "glass_dock": "rgba(246, 240, 231, 0.66)",
    "rim_border": "rgba(74, 58, 46, 0.12)",
    "rim_light": "rgba(255, 251, 244, 0.95)",
    "text_primary": "#2A2320",
    "text_secondary": "#695C53",
    "text_tertiary": "#9A8D83",
    "accent": "#4A4EB0",
    "accent_fill": "#4A4EB0"
  }
};
