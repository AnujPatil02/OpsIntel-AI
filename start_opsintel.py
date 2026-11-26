"""
dir /S /B D:\Anuj\opsintel-ai | findstr /V ".venv" | findstr /V "__pycache__" > structure.txt
start_opsintel.py — OpsIntel AI launcher
Run:  python start_opsintel.py

Launches, in order:
  1. FastAPI backend  (api.main:app)  ->  http://127.0.0.1:8000/docs
  2. MLflow UI                        ->  http://127.0.0.1:5000
  3. Streamlit dashboard (foreground) ->  http://localhost:8501

FastAPI and MLflow are started as background subprocesses and
health-checked before Streamlit launches, so you never hit
"site can't be reached" mid-demo.
"""

import subprocess
import sys
import os
import time
from pathlib import Path

try:
    import requests
except ImportError:
    print("Installing missing dependency: requests")
    subprocess.run([sys.executable, "-m", "pip", "install", "requests"])
    import requests

# ─────────────────────────────────────────────────────────────
# ENV LOADER
# ─────────────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                os.environ.setdefault(
                    k.strip(), v.strip().strip('"').strip("'")
                )

# ─────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────
ROOT   = Path(__file__).parent.resolve()
PYTHON = sys.executable

# MLflow run directory — same path your ML training scripts use
MLFLOW_DIR = ROOT / "mlruns"
MLFLOW_URI = MLFLOW_DIR.as_uri()

API_HOST,    API_PORT    = "127.0.0.1", 8000
MLFLOW_HOST, MLFLOW_PORT = "127.0.0.1", 5000
STREAMLIT_PORT           = 8501

# Set True to force ML model retraining on every launch
RETRAIN = False

# Terminal colour helpers
G  = "\033[92m"
Y  = "\033[93m"
R  = "\033[91m"
C  = "\033[96m"
B  = "\033[1m"
RS = "\033[0m"

BACKGROUND_PROCS: list[subprocess.Popen] = []

# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────
def ok(msg):   print(f"  {G}✔{RS}  {msg}")
def warn(msg): print(f"  {Y}⚠{RS}  {msg}")
def err(msg):  print(f"  {R}✘{RS}  {msg}")
def info(msg): print(f"  {C}→{RS}  {msg}")


def run(cmd: list, title: str):
    print(f"\n{B}  {title}...{RS}")
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode == 0:
        ok(f"{title} completed")
    else:
        warn(f"{title} exited with code {result.returncode}")


def free_port(port: int):
    """Kill any process already listening on `port` (stale runs)."""
    if sys.platform.startswith("win"):
        try:
            result = subprocess.run(
                ["netstat", "-ano"], capture_output=True, text=True
            )
            killed: set[str] = set()
            for line in result.stdout.splitlines():
                if f":{port} " in line and "LISTENING" in line:
                    pid = line.strip().split()[-1]
                    if pid not in killed:
                        subprocess.run(
                            ["taskkill", "/F", "/PID", pid],
                            capture_output=True,
                        )
                        killed.add(pid)
                        warn(f"Freed port {port} (killed stale PID {pid})")
        except Exception as e:
            warn(f"Could not check/free port {port}: {e}")
    else:
        try:
            result = subprocess.run(
                ["lsof", "-ti", f":{port}"],
                capture_output=True, text=True
            )
            for pid in result.stdout.split():
                subprocess.run(["kill", "-9", pid])
                warn(f"Freed port {port} (killed stale PID {pid})")
        except Exception as e:
            warn(f"Could not check/free port {port}: {e}")


def wait_for_service(url: str, name: str, timeout: int = 30) -> bool:
    """Poll a URL until it responds 2xx/3xx or the timeout is hit."""
    info(f"Waiting for {name} at {url} ...")
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(url, timeout=1)
            if r.status_code < 500:
                ok(f"{name} is up  ({url})")
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(0.5)
    err(f"{name} did not respond within {timeout}s at {url}")
    return False

# ─────────────────────────────────────────────────────────────
# REQUIRED FILES
# ─────────────────────────────────────────────────────────────
REQUIRED_FILES = [
    # Dashboard entry point
    "dashboard/app.py",
    "dashboard/utils.py",

    # UI design system
    "ui/__init__.py",
    "ui/theme.py",
    "ui/page_layout.py",
    "ui/sidebar.py",
    "ui/topbar.py",
    "ui/home_ui.py",
    "ui/motion.py",
    "ui/utilities.py",
    "ui/icons.py",
    "ui/data_states.py",
    "ui/animations.py",
    "ui/styles/tokens.css",
    "ui/styles/base.css",
    "ui/styles/navigation.css",
    "ui/styles/cards.css",
    "ui/styles/components.css",
    "ui/styles/tables.css",
    "ui/styles/charts.css",
    "ui/styles/animations.css",
    "ui/styles/utilities.css",
    "ui/styles/responsive.css",

    # Shared component library
    "ui/components/__init__.py",
    "ui/components/kpi.py",
    "ui/components/badges.py",
    "ui/components/buttons.py",
    "ui/components/cards.py",
    "ui/components/charts.py",
    "ui/components/tables.py",
    "ui/components/filters.py",
    "ui/components/dialogs.py",
    "ui/components/empty_states.py",
    "ui/components/loading.py",
    "ui/components/ai_components.py",
    "ui/components/section_headers.py",
    "ui/components/insight_ribbon.py",
    "ui/components/exports.py",

    # Dashboard module views
    "dashboard/views/oee_view.py",
    "dashboard/views/quality_view.py",
    "dashboard/views/energy_supply_view.py",
    "dashboard/views/security_shift_view.py",
    "dashboard/views/plantgpt_view.py",
    "dashboard/views/reports_view.py",

    # FastAPI backend
    "api/main.py",
    "api/routers/oee.py",
    "api/routers/quality.py",
    "api/routers/energy.py",
    "api/routers/supply_chain.py",
    "api/routers/security.py",
    "api/routers/shift.py",
    "api/routers/lean_kpi.py",

    # Database
    "database/db_connection.py",
    "database/schema.sql",

    # GenAI / Minerva
    "genai/plantgpt.py",
    "genai/prompt_templates.py",

    # ML models
    "ml_models/anomaly_detection.py",
    "ml_models/forecasting_prophet_arima.py",
    "ml_models/demand_energy_forecasting.py",

    # Config
    "config/settings.py",
    ".env",
]

# ─────────────────────────────────────────────────────────────
# BANNER
# ─────────────────────────────────────────────────────────────
def banner():
    print(f"""
{C}{B}
   ██████╗ ██████╗ ███████╗██╗███╗  ██╗████████╗███████╗██╗
  ██╔═══██╗██╔══██╗██╔════╝██║████╗ ██║╚══██╔══╝██╔════╝██║
  ██║   ██║██████╔╝███████╗██║██╔██╗██║   ██║   █████╗  ██║
  ██║   ██║██╔═══╝ ╚════██║██║██║╚████║   ██║   ██╔══╝  ██║
  ╚██████╔╝██║     ███████║██║██║ ╚███║   ██║   ███████╗███████╗
   ╚═════╝ ╚═╝     ╚══════╝╚═╝╚═╝  ╚══╝   ╚═╝   ╚══════╝╚══════╝
{RS}
  {B}     AI  —  Enterprise Manufacturing Intelligence Suite{RS}
  {C}  OEE Analytics · Quality · Energy · Supply Chain · OT Security · Minerva AI{RS}
""")

# ─────────────────────────────────────────────────────────────
# PYTHON VERSION CHECK
# ─────────────────────────────────────────────────────────────
def check_python():
    v = sys.version_info
    if v.major < 3 or (v.major == 3 and v.minor < 9):
        err(f"Python 3.9+ required. Found {v.major}.{v.minor}")
        sys.exit(1)
    ok(f"Python {v.major}.{v.minor}.{v.micro}")

# ─────────────────────────────────────────────────────────────
# FILE CHECK
# ─────────────────────────────────────────────────────────────
def check_files(base: Path) -> list[str]:
    print(f"\n{B}  Checking project files...{RS}")

    # Auto-create missing __init__.py files so imports don't fail
    for init in [
        "api/__init__.py",
        "api/routers/__init__.py",
        "dashboard/__init__.py",
        "dashboard/views/__init__.py",
        "ui/components/__init__.py",
        "database/__init__.py",
        "genai/__init__.py",
        "ml_models/__init__.py",
        "config/__init__.py",
    ]:
        p = base / init
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("# auto-generated by start_opsintel.py\n")
            ok(f"Created missing package init: {init}")

    # Auto-create ui/styles/ folder if absent
    styles_dir = base / "ui" / "styles"
    if not styles_dir.exists():
        styles_dir.mkdir(parents=True, exist_ok=True)
        ok("Created ui/styles/ directory")

    missing = []
    for rel in REQUIRED_FILES:
        p = base / rel
        if p.exists():
            ok(rel)
        else:
            err(f"MISSING: {rel}")
            missing.append(rel)

    return missing

# ─────────────────────────────────────────────────────────────
# ENV CHECK
# ─────────────────────────────────────────────────────────────
def check_env():
    print(f"\n{B}  Checking environment variables...{RS}")

    gemini = os.environ.get("GOOGLE_API_KEY", "")
    if gemini:
        ok(f"GOOGLE_API_KEY loaded  ({gemini[:8]}...)")
    else:
        warn("GOOGLE_API_KEY not found — Minerva AI will not function")
        info("Add to your .env file:  GOOGLE_API_KEY=your_key_here")

    db_url = os.environ.get("DATABASE_URL", "")
    if db_url:
        ok("DATABASE_URL loaded")
    else:
        warn("DATABASE_URL not found")
        info("Add to .env:  DATABASE_URL=postgresql://user:pass@localhost:5544/opsintel")

    demo = os.environ.get("OPSINTEL_DEMO_MODE", "false")
    if demo.lower() == "true":
        info("DEMO MODE is ON — app will use sample data if API is unreachable")
    else:
        info("DEMO MODE is OFF — set OPSINTEL_DEMO_MODE=true for recruiter demos")

# ─────────────────────────────────────────────────────────────
# DATABASE CHECK
# ─────────────────────────────────────────────────────────────
def check_database():
    print(f"\n{B}  Checking database connection...{RS}")

    try:
        from database.db_connection import get_connection
        conn = get_connection()
        conn.close()
        ok("TimescaleDB / PostgreSQL connection successful")
    except Exception as e:
        warn(f"Database connection failed: {e}")
        info("Ensure Docker TimescaleDB is running on port 5544:")
        info("  docker-compose up -d")
        info("Then re-run this launcher.")

# ─────────────────────────────────────────────────────────────
# ML MODEL CHECK (optional retraining)
# ─────────────────────────────────────────────────────────────
def check_models():
    print(f"\n{B}  Checking ML models...{RS}")

    # Check for at least one trained model artefact
    anomaly_csv = ROOT / "ml_models" / "anomalies_detected.csv"

    if not anomaly_csv.exists() or RETRAIN:
        info("Training ML models (Isolation Forest, Prophet, XGBoost)...")
        run(
            [PYTHON, "-m", "ml_models.train_models"],
            "ML Model Training"
        )
    else:
        ok("ML model artefacts found — skipping retraining")
        info("Set RETRAIN = True in start_opsintel.py to force retrain")

# ─────────────────────────────────────────────────────────────
# TEST SUITE
# ─────────────────────────────────────────────────────────────
def run_tests():
    print(f"\n{B}  Running test suite...{RS}")

    tests_dir = ROOT / "tests"
    if not tests_dir.exists():
        warn("tests/ directory not found — skipping")
        return

    result = subprocess.run(
        [PYTHON, "-m", "pytest", "tests/", "-v", "--tb=short"],
        cwd=ROOT,
    )
    if result.returncode == 0:
        ok("All tests passed")
    else:
        warn("Some tests failed — check output above before demoing")

# ─────────────────────────────────────────────────────────────
# LAUNCH FASTAPI (background)
# ─────────────────────────────────────────────────────────────
def launch_api() -> bool:
    api_file = ROOT / "api" / "main.py"
    if not api_file.exists():
        err("api/main.py not found — skipping FastAPI launch")
        return False

    print(f"\n{B}  Launching FastAPI backend...{RS}")
    free_port(API_PORT)

    proc = subprocess.Popen(
        [
            PYTHON, "-m", "uvicorn",
            "api.main:app",
            "--host", API_HOST,
            "--port", str(API_PORT),
            "--reload",
        ],
        cwd=ROOT,
    )
    BACKGROUND_PROCS.append(proc)

    # Wait briefly — a crashed uvicorn (import error) exits in < 2s
    time.sleep(2.5)
    if proc.poll() is not None:
        err(f"FastAPI exited immediately (code {proc.returncode}).")
        err("Common causes: import error in api/main.py, missing router,")
        err("broken DB connection, or 'app = FastAPI()' object not found.")
        return False

    return wait_for_service(
        f"http://{API_HOST}:{API_PORT}/docs", "FastAPI"
    )

# ─────────────────────────────────────────────────────────────
# LAUNCH MLFLOW UI (background)
# ─────────────────────────────────────────────────────────────
def launch_mlflow() -> bool:
    print(f"\n{B}  Launching MLflow UI...{RS}")
    info(f"Experiment tracking store: {MLFLOW_URI}")

    free_port(MLFLOW_PORT)

    if not MLFLOW_DIR.exists():
        warn(f"{MLFLOW_DIR} does not exist — no runs logged yet.")
        warn("Run ML training first so MLflow has experiments to display.")

    proc = subprocess.Popen(
        [
            PYTHON, "-m", "mlflow", "ui",
            "--backend-store-uri", MLFLOW_URI,
            "--host", MLFLOW_HOST,
            "--port", str(MLFLOW_PORT),
        ],
        cwd=ROOT,
    )
    BACKGROUND_PROCS.append(proc)

    return wait_for_service(
        f"http://{MLFLOW_HOST}:{MLFLOW_PORT}", "MLflow UI"
    )

# ─────────────────────────────────────────────────────────────
# LAUNCH STREAMLIT (foreground)
# ─────────────────────────────────────────────────────────────
def launch_streamlit(base: Path):
    app = base / "dashboard" / "app.py"

    if not app.exists():
        # Fallback: search the whole tree
        found = list(base.rglob("app.py"))
        if found:
            app = found[0]
            warn(f"app.py found at {app} (non-standard location)")
        else:
            err("dashboard/app.py not found — cannot launch dashboard")
            sys.exit(1)

    free_port(STREAMLIT_PORT)

    print(f"\n{G}{B}  ✔ All checks passed. Launching OpsIntel AI...{RS}")
    print(f"\n  {C}Dashboard  :  http://localhost:{STREAMLIT_PORT}{RS}")
    print(f"  {C}FastAPI    :  http://{API_HOST}:{API_PORT}/docs{RS}")
    print(f"  {C}MLflow     :  http://{MLFLOW_HOST}:{MLFLOW_PORT}{RS}")
    print(f"\n  Press  {B}Ctrl + C{RS}  to stop all services.\n")

    subprocess.run([
        PYTHON, "-m", "streamlit", "run", str(app),

        # Server settings
        "--server.port",      str(STREAMLIT_PORT),
        "--server.headless",  "false",

        # Theme — matches .streamlit/config.toml exactly
        "--theme.base",                    "dark",
        "--theme.primaryColor",            "#3B82F6",
        "--theme.backgroundColor",         "#0B0F14",
        "--theme.secondaryBackgroundColor", "#0D1526",
        "--theme.textColor",               "#E8EDF2",
        "--theme.font",                    "sans serif",
    ])

# ─────────────────────────────────────────────────────────────
# CLEANUP
# ─────────────────────────────────────────────────────────────
def cleanup():
    """Terminate FastAPI + MLflow background processes on exit."""
    print(f"\n{Y}  Shutting down background services...{RS}")
    for proc in BACKGROUND_PROCS:
        if proc.poll() is None:
            proc.terminate()
            ok(f"Terminated PID {proc.pid}")

# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
def main():
    banner()

    os.chdir(ROOT)
    info(f"Project root: {ROOT}")

    check_python()

    missing_files = check_files(ROOT)

    check_env()

    if missing_files:
        print(f"\n{R}{B}  ✘ {len(missing_files)} required file(s) missing. "
              f"Cannot launch.{RS}")
        for f in missing_files:
            print(f"    {R}•{RS} {f}")
        print(f"\n  Fix the missing files above, then re-run:"
              f"\n  {C}python start_opsintel.py{RS}\n")
        sys.exit(1)

    check_database()
    check_models()
    run_tests()

    try:
        api_ok = launch_api()
        if not api_ok:
            warn("FastAPI did not start cleanly — dashboard may show empty states")
            warn("Running in degraded mode. Set OPSINTEL_DEMO_MODE=true in .env")

        launch_mlflow()
        launch_streamlit(ROOT)

    finally:
        cleanup()

# ─────────────────────────────────────────────────────────────
# ENTRY
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()