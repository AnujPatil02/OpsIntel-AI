"""
Card Type 3 — KPI Component.

Changes in this pass:
  - Added `text_value: str | None`. When provided, the card renders that
    string directly instead of running the numeric count-up animation.
    This exists so categorical KPIs (e.g. Peak Shift = "C") can render
    through the SAME fixed-height iframe as every numeric KPI card,
    guaranteeing identical visual height — a hand-rolled st.markdown div
    living in Streamlit's normal DOM does not get the same hard clamp an
    iframe's explicit height does, which is what caused the Peak Shift
    card to render slightly taller than its neighbors.
  - Added `module` param (left-border accent priority: status > module >
    brand_alt) so no KPI card ever renders with an invisible neutral
    border.
  - Added a hover rule to the card's own CSS (background lift + border
    brighten), matching the hover treatment given to every other card
    class in page_layout.py's universal hover block — this card can't
    be reached by that global CSS since it lives inside an iframe.
"""
import streamlit.components.v1 as components
from ui.theme import COLORS, FONTS, MODULE_COLORS

CARD_HEIGHT = 120
NEUTRAL_BORDER = COLORS["border"]
RADIUS_CARD = "14px"


def kpi_card(label: str, value: float = 0.0, delta: float | None = None,
             prefix: str = "", suffix: str = "", status: str | None = None,
             module: str | None = None, accent: str | None = None,
             decimals: int = 1, sparkline: list[float] | None = None,
             key: str = "", large: bool = False, icon: str | None = None,
             unit: str = "", comparison: str | None = None,
             highlight: bool = False, text_value: str | None = None):
    """
    Left-border color priority: accent (explicit override) > status
    (health) > module (thematic) > brand_alt (fallback). `accent` lets a
    caller give each card in a row a genuinely distinct color rather than
    all sharing one module color.
    """
    if accent:
        border_color = accent
    elif status:
        border_color = COLORS.get(status, COLORS["brand_alt"])
    elif module:
        border_color = MODULE_COLORS.get(module, COLORS["brand_alt"])
    else:
        border_color = COLORS["brand_alt"]
    accent = border_color  # keep rest of function using `accent` as before

    height = 168 if large else CARD_HEIGHT
    value_size = 42 if large else 26

    trend_html = ""
    if delta is not None:
        arrow = "▲" if delta >= 0 else "▼"
        d_color = COLORS["good"] if delta >= 0 else COLORS["critical"]
        trend_html = f'<span style="color:{d_color}; font-size:12px; font-weight:600;">{arrow} {abs(delta):.1f}%</span>'

    spark_svg = ""
    if sparkline and len(sparkline) > 1 and text_value is None:
        w, h = 100, 16
        lo, hi = min(sparkline), max(sparkline)
        rng = (hi - lo) or 1
        pts = " ".join(f"{i*w/(len(sparkline)-1):.1f},{h-((v-lo)/rng)*h:.1f}" for i, v in enumerate(sparkline))
        spark_svg = (f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:16px;margin-top:auto;" '
                      f'preserveAspectRatio="none"><polyline points="{pts}" fill="none" stroke="{accent}" stroke-width="2"/></svg>')

    comp_html = f'<div style="font-size:11px; color:{COLORS["text_secondary"]}; margin-top:2px;">{comparison}</div>' if comparison else ""
    highlight_class = "highlight" if highlight else ""

    if text_value is not None:
        initial_display = text_value
        script_block = ""  # no count-up for text values
    else:
        formatted_value = f"{value:,.{decimals}f}"
        initial_display = f"{prefix}{formatted_value}{suffix}"
        script_block = f"""
        <script>
            const el = document.getElementById("val-{key}");
            const target = {value}; const duration = 650; let start = null;
            function fmt(n, dec) {{
                return n.toFixed(dec).replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ',');
            }}
            el.firstChild.textContent = "{prefix}" + fmt(0, {decimals}) + "{suffix}";
            function step(ts) {{
                if (!start) start = ts;
                const p = Math.min((ts - start) / duration, 1);
                el.firstChild.textContent = "{prefix}" + fmt(target * p, {decimals}) + "{suffix}";
                if (p < 1) requestAnimationFrame(step);
            }}
            requestAnimationFrame(step);
        </script>
        """

    html = f"""
    <html><head><style>
        html,body {{ margin:0; padding:0; background:transparent; font-family:{FONTS['body']}; overflow:hidden; }}
        .card {{
            background: rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.10);
            border-left: 3px solid {accent}; border-radius:{RADIUS_CARD}; padding:14px 18px;
            box-sizing:border-box; height:100%; display:flex; flex-direction:column; justify-content:flex-start;
            transition: background 200ms cubic-bezier(0.22,1,0.36,1), border-color 200ms ease;
        }}
        .card:hover {{
            background: rgba(255,255,255,0.08);
            border-color: rgba(255,255,255,0.18);
        }}
        .card.highlight {{ animation: valueHighlight 450ms cubic-bezier(0.22,1,0.36,1) both; }}
        @keyframes valueHighlight {{ 0% {{ background: rgba(59,130,246,0.18); }} 100% {{ background: rgba(255,255,255,0.05); }} }}
        .top-row {{ display:flex; justify-content:space-between; align-items:flex-start; }}
        .label {{
            font-size:11px; color:{COLORS['text_secondary']}; text-transform:uppercase; letter-spacing:0.06em;
            white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:75%;
        }}
        .value {{ font-family:{FONTS['mono']}; font-weight:700; color:{COLORS['text']}; margin-top:4px; }}
        .unit {{ font-size:13px; color:{COLORS['text_secondary']}; margin-left:4px; }}
    </style></head>
    <body>
        <div class="card {highlight_class}">
            <div class="top-row">
                <div class="label">{icon or ''} {label}</div>
                {trend_html}
            </div>
            <div class="value" id="val-{key}" style="font-size:{value_size}px;">{initial_display}<span class="unit">{unit}</span></div>
            {comp_html}
            {spark_svg}
        </div>
        {script_block}
    </body></html>
    """
    components.html(html, height=height)