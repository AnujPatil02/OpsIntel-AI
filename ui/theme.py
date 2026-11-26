"""
Single source of truth for color tokens, fonts, and Plotly styling.

page_layout.inject_global_css() writes every value in COLORS/MODULE_COLORS
into CSS custom properties (--oi-*) at runtime, so ui/styles/*.css and this
file can never drift out of sync — CSS should reference var(--oi-x), never
hardcode a hex value that duplicates something here.

Bug fixes vs. previous version (module color collisions):
  - MODULE_COLORS["energy"] used to equal COLORS["brand_alt"] (#06B6D4) —
    Energy Intelligence and the Command Center/cross-domain accent were
    visually identical. Energy now gets its own teal.
  - MODULE_COLORS["supply"] used to equal COLORS["info"] (#3B82F6), which
    is also the sidebar/logo brand blue — Supply Chain charts were
    indistinguishable from generic "brand" UI. Supply now gets gold,
    matching the ₹/financial color convention used for COPQ, revenue loss,
    net savings, etc.
  - MODULE_COLORS["quality"] used to equal COLORS["warning"] — a quality
    module accent should not be pixel-identical to a literal warning
    state. Quality now gets its own crimson/rose.
All changes are additive (new keys), nothing already in use was removed.
"""

COLORS = {
    # Layered dark surfaces (canvas -> workspace -> panel -> elevated)
    "bg": "#0B0F14",
    "bg_secondary": "#10151D",
    "surface": "#141A22",
    "surface_hover": "#1A222D",
    "surface_elevated": "#1E2733",   # NEW — modals, dialogs, drawer-style panels
    "border": "#232B36",

    # Brand — sidebar/logo stays locked blue; brand_alt is the Command
    # Center / cross-domain analytical accent (kept distinct from any module)
    "brand": "#3B82F6",
    "brand_alt": "#06B6D4",
    "orange": "#FF8A00",

    # Status colors (universal — health semantics, independent of module)
    "success": "#00C48C",
    "good": "#00C48C",
    "warning": "#FFC53D",
    "critical": "#FF3B3B",
    "danger": "#FF3B3B",
    "error": "#FF3B3B",
    "info": "#3B82F6",
    "ai": "#8B5CF6",

    # Module-dedicated hues (fix collisions above)
    "quality": "#F43F5E",     # NEW — crimson/rose, distinct from warning amber
    "teal": "#14B8A6",        # NEW — Energy's own teal, distinct from brand_alt cyan
    "gold": "#EAB308",        # NEW — Supply Chain / financial figures (₹)

    # Text
    "text": "#E8EDF2",
    "text_secondary": "#8B97A6",
    "text_muted": "#8B97A6",
    "text_disabled": "#5A6472",

    # Back-compat aliases — kept so nothing importing these breaks
    "neutral": "#8B97A6",
    "muted": "#8B97A6",
    "text_light": "#E8EDF2",
    "secondary": "#10151D",
    "card": "#141A22",
}


MODULE_COLORS = {
    "production": COLORS["orange"],
    "oee": COLORS["orange"],
    "quality": COLORS["quality"],     # was COLORS["warning"] — fixed
    "energy": COLORS["teal"],         # was COLORS["brand_alt"] — fixed
    "supply": COLORS["gold"],         # was COLORS["info"] — fixed
    "security": "#8A2F35",            # locked: muted maroon, not bright red
    "ai": COLORS["ai"],               # locked: purple
    "brand": COLORS["brand_alt"],     # Command Center / cross-domain
}

# --- ADD to COLORS dict in theme.py ---
COLORS.update({
    "sidebar_bg": "#0D1219",      # change this hex to pick any sidebar color
    "sidebar_border": "#1C242F",
})

CATEGORICAL_PALETTE = [
    COLORS["brand_alt"], COLORS["orange"], COLORS["ai"],
    COLORS["gold"], COLORS["teal"], COLORS["quality"],
    COLORS["success"], COLORS["info"],
]

def module_color(key: str) -> str:
    """Safe lookup with a sane fallback — use this instead of indexing
    MODULE_COLORS directly in new code, so an unrecognised key degrades to
    the neutral brand accent instead of raising a KeyError mid-render."""
    return MODULE_COLORS.get(key, COLORS["brand_alt"])


FONTS = {
    "heading": "'Space Grotesk', sans-serif",
    "serif_brand": "'Fraunces', serif",   # legacy — not used by new components
    "body": "'Inter', sans-serif",
    "mono": "'IBM Plex Mono', monospace",  # KPI values, IDs, timestamps, %
}

GOOGLE_FONTS_IMPORT = (
    "https://fonts.googleapis.com/css2?"
    "family=Space+Grotesk:wght@500;600;700&"
    "family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&"
    "family=Inter:wght@400;500;600&"
    "family=IBM+Plex+Mono:wght@500;600&display=swap"
)

# Language rule (Forge Intelligence spec): OpsIntel is a BI/analytics layer
# on historical data, not a live telemetry system — never claim "LIVE" for
# data recency. Use this constant anywhere a timestamp label is rendered.
DATA_STATUS_LABEL = "DATA AS OF"


def get_plotly_template(**overrides) -> dict:
    """
    ONE shared Plotly template. Includes unified hover mode and a chart
    entrance transition by default — pass overrides as kwargs (never pass
    them separately alongside this call, or you'll get a 'multiple values
    for keyword argument' TypeError).
    """
    base = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=COLORS["surface"],
        font=dict(family=FONTS["body"], color=COLORS["text"], size=13),
        xaxis=dict(gridcolor="rgba(255,255,255,0.10)", zeroline=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.10)", zeroline=False),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)", title_text=""),
        margin=dict(l=40, r=20, t=10, b=40),
        hovermode="x unified",
        hoverlabel=dict(bgcolor=COLORS["surface_hover"], font_family=FONTS["body"],
                         font_color=COLORS["text"], bordercolor=COLORS["border"]),
        transition=dict(duration=600, easing="cubic-in-out"),
    )
    base.update(overrides)
    return base


def status_color(value: float, good_min: float = 85, warn_min: float = 70) -> str:
    if value >= good_min:
        return COLORS["success"]
    if value >= warn_min:
        return COLORS["warning"]
    return COLORS["critical"]