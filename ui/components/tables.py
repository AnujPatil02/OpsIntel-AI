"""
Enterprise Table. Uses streamlit-aggrid when available; falls back to a
styled st.dataframe if the dependency isn't installed yet, so nothing
crashes mid-demo if you forget to pip install it.

Fixes vs. previous version:
  - Was importing render_empty_state from ui.components.empty_states,
    which only has that name because empty_states.py itself imports it
    from ui.data_states — a working but indirect chain that breaks if
    empty_states.py's own imports are ever reorganized. Now imports
    directly from ui.data_states.
  - Was rendering its own inline copy of the analytics-card-header HTML
    instead of reusing analytics_card_header() from cards.py — meaning
    tables had no way to receive the module-accent left border that
    chart cards just got. Now reuses it directly (DRY, and tables get
    the same module-accent capability for free).
"""
import streamlit as st
import pandas as pd
from ui.data_states import render_empty_state
from ui.components.cards import analytics_card_header

try:
    from st_aggrid import AgGrid, GridOptionsBuilder  # type: ignore[import-not-found]
    AGGRID_AVAILABLE = True
except ImportError:
    AGGRID_AVAILABLE = False


def enterprise_table(df: pd.DataFrame, title: str = "", subtitle: str = "",
                      height: int = 380, module: str = "brand"):
    if title:
        analytics_card_header(title, subtitle, module)

    if df.empty:
        render_empty_state("No records available for the selected filters.")
        return

    if AGGRID_AVAILABLE:
        gb = GridOptionsBuilder.from_dataframe(df)
        gb.configure_default_column(sortable=True, filter=True, resizable=True)
        gb.configure_pagination(paginationAutoPageSize=False, paginationPageSize=10)
        grid_options = gb.build()
        AgGrid(df, gridOptions=grid_options, height=height, theme="alpine-dark",
               fit_columns_on_grid_load=True, allow_unsafe_jscode=False)
    else:
        st.caption("Tip: run `pip install streamlit-aggrid` for sortable/filterable enterprise tables.")
        st.dataframe(df, use_container_width=True, height=height)