"""
BI Command Center — embeds the Power BI project as a downloadable
file plus a screenshot gallery, since live Power BI Service publishing
isn't available (no work/school Microsoft account).
"""
import streamlit as st
from ui.components.section_headers import section_header
from ui.utilities import spacer

PBIX_DOWNLOAD_URL = "GITHUB_RAW_LINK"  # replace with your actual GitHub raw link

PAGES = [
    "Executive Command Center",
    "OEE Performance & Benchmarking",
    "Quality & COPQ",
    "Energy & Sustainability",
    "Supply Chain",
    "Anomaly & Forecast",
    "Root Cause & Action",
]


def render(plant_id: int = None):
    st.title("BI Command Center")
    st.caption("Synthetic manufacturing data · published for demonstration purposes")

    section_header("Power BI", "Enterprise KPI benchmarking & drill-through", module="brand")
    st.markdown(
        "**Power BI is not hosted live** — download the file below to explore "
        "all pages interactively in free Power BI Desktop."
    )
    st.markdown(f"[⬇ Download opsintel_dashboard.pbix]({PBIX_DOWNLOAD_URL})")

    spacer(16)

    cols = st.columns(2)
    for i, page_name in enumerate(PAGES):
        with cols[i % 2]:
            st.image(
                f"assets/powerbi_screenshots/{page_name.lower().replace(' ', '_').replace('&', 'and')}.png",
                caption=page_name,
            )