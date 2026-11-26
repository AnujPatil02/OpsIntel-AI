"""
Central configuration — API URLs, defaults, feature flags. Nothing in
ui/ or dashboard/ should hardcode these values directly; import from here.
"""
import os

# ---- API ----
API_BASE_URL = os.getenv("OPSINTEL_API_BASE", "http://localhost:8000")
API_TIMEOUT_SECONDS = 8
API_CACHE_TTL_SECONDS = 300

# ---- Defaults ----
DEFAULT_PLANT_ID = 1
DEFAULT_SHIFT = "Morning"
DEFAULT_DEPARTMENT = "Assembly"

# ---- Feature flags ----
DEMO_MODE = os.getenv("OPSINTEL_DEMO_MODE", "false").lower() == "true"
ENABLE_EXPORT_PDF = False   # not yet implemented, see reports_view.py
ENABLE_SCHEDULING = False   # not yet implemented

# ---- App metadata ----
APP_NAME = "OpsIntel AI"
APP_VERSION = "v1.0"
APP_TAGLINE = "Enterprise Manufacturing Intelligence Platform"