"""
JS effects via components.html — kept minimal (typewriter for Minerva AI
only). count_up() was removed: kpi_card() now embeds its own count-up
script inline so the whole card is one self-contained iframe document —
splitting a styled div from its animation across two calls was the bug.

Fix: 'IBM Plex Mono',monospace hardcoded instead of FONTS["mono"] — same
scattering issue fixed in the other iframe-based component (kpi.py).
"""
import streamlit.components.v1 as components
from ui.theme import COLORS, FONTS


def typing_stream(text: str, speed_ms: int = 18, key: str = ""):
    safe_text = (text.replace("\\", "\\\\").replace("`", "'")
                     .replace("\n", "\\n").replace('"', '\\"'))
    height = max(60, 22 * (len(text) // 70 + 2))
    html = f"""
    <html><head><style>
        html,body {{ margin:0; padding:0; background:transparent; }}
        .txt {{ font-family:{FONTS['mono']}; font-size:14px;
                color:{COLORS['text']}; line-height:1.6; white-space:pre-wrap; }}
    </style></head>
    <body>
        <div class="txt" id="type-{key}"></div>
        <script>
            const el = document.getElementById("type-{key}");
            const full = "{safe_text}";
            let i = 0;
            function tick() {{
                if (i <= full.length) {{
                    el.textContent = full.slice(0, i);
                    i++;
                    setTimeout(tick, {speed_ms});
                }}
            }}
            tick();
        </script>
    </body></html>
    """
    components.html(html, height=height)