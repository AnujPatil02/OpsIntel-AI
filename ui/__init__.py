from ui.theme import COLORS, FONTS, MODULE_COLORS, get_plotly_template, status_color
from ui.page_layout import apply_page_config, inject_global_css, bento_row
from ui.sidebar import render_sidebar
from ui.topbar import render_topbar, render_breadcrumb_row, render_context_strip, render_status_footer
from ui.data_states import render_skeleton, render_empty_state, render_backend_not_connected, render_error_state
from ui.icons import icon
from ui.utilities import spacer
from ui.components.page_header import render_page_header
from ui.components import (
    kpi_card, badge, status_badge, primary_button, secondary_button, ghost_button, danger_button,
    hero_card_open, hero_card_close, analytics_card_header, analytics_card_footer,
    info_card, alert_card, module_nav_card, executive_summary_row,
    oee_gauge, enterprise_table, chip_filter, show_dialog,
    empty_state, render_empty_state, recommendation_block, prediction_card,
    confidence_badge, ai_recommendation_card, section_header, section_container,
)
from ui.home_ui import render_dashboard_overview