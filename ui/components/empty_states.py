"""
Thin re-export layer — actual logic lives in ui/data_states.py.

Fix (2nd pass, now that render_empty_state's real signature is known):
the first fix stopped the TypeError crash but concatenated suggestion/
subtext into the message string and called render_empty_state with only
one argument — which meant render_empty_state's OWN default suggestion
text ("Try changing the date range...") silently appeared under every
empty state regardless, even ones that explicitly passed suggestion=""
intending no secondary text (e.g. home_ui.py's "Plant operating
normally" case). Now passes suggestion straight through to the
parameter that already exists for exactly this purpose.
"""
from ui.data_states import render_empty_state, render_backend_not_connected, render_error_state


def empty_state(message: str = "No records available for the selected filters.",
                 suggestion: str = "", subtext: str = "", icon: str = "◇"):
    render_empty_state(message, suggestion=(suggestion or subtext))