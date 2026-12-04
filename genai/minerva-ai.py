"""
Minerva AI — queries relevant API endpoints based on keywords in the
question, then asks Gemini to synthesize a natural language answer
grounded in that real data.

Fixes vs. previous version:
  - ask_minerva_ai() had no error handling around the Gemini call — a
    missing API key or a transient Gemini outage crashed the entire
    Streamlit page with a raw traceback, unlike every other data source
    in this app (which all degrade to an honest "not connected" state).
    Now catches and returns a plain message instead.
  - Failed fetch() calls were injected into the LLM's context as literal
    exception text (e.g. "[Could not fetch ...: Connection refused]"),
    which the model could reference as if it were real plant data.
    gather_context() now filters those out before building the prompt.

Run standalone test: python genai/minerva-ai.py
"""

import sys
from pathlib import Path
import requests
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

sys.path.append(str(Path(__file__).resolve().parent.parent))
from genai.prompt_templates import build_prompt


load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

API_BASE = "http://localhost:8000"
FETCH_FAILURE_PREFIX = "[Could not fetch"


def fetch(endpoint: str) -> str:
    """Fetch JSON from FastAPI, return as compact string for LLM context."""
    try:
        r = requests.get(f"{API_BASE}{endpoint}", timeout=5)
        r.raise_for_status()
        return str(r.json()[:20])  # cap context size
    except Exception as e:
        return f"{FETCH_FAILURE_PREFIX} {endpoint}: {e}]"


def gather_context(question: str, plant_id: int = 1) -> str:
    """
    Simple keyword routing: pull relevant data based on what the
    question is about. Not a full agent — deterministic and cheap.
    """
    q = question.lower()
    context_parts = []

    if any(w in q for w in ["oee", "efficiency", "drop", "performance"]):
        context_parts.append(f"Weekly OEE ranking: {fetch('/oee/weekly-ranking')}")
        context_parts.append(f"Downtime Pareto plant {plant_id}: {fetch(f'/oee/downtime-pareto/{plant_id}')}")

    if any(w in q for w in ["quality", "defect", "copq", "yield"]):
        context_parts.append(f"FPY by SKU: {fetch('/quality/fpy-by-sku')}")
        context_parts.append(f"COPQ plant {plant_id}: {fetch(f'/quality/copq/{plant_id}')}")

    if any(w in q for w in ["energy", "kwh", "carbon", "emission"]):
        context_parts.append(f"Energy by shift plant {plant_id}: {fetch(f'/energy/energy-by-shift/{plant_id}')}")
        context_parts.append(f"Carbon per unit plant {plant_id}: {fetch(f'/energy/carbon-per-unit/{plant_id}')}")

    if any(w in q for w in ["supplier", "stock", "material", "shortage"]):
        context_parts.append(f"Supplier scorecard: {fetch('/supply-chain/supplier-scorecard')}")
        context_parts.append(f"Material risk: {fetch('/supply-chain/material-risk')}")

    if any(w in q for w in ["security", "cyber", "risk", "asset"]):
        context_parts.append(f"Asset risk: {fetch('/security/asset-risk')}")

    if any(w in q for w in ["shift", "operator", "overtime"]):
        context_parts.append(f"Shift productivity plant {plant_id}: {fetch(f'/shift/productivity/{plant_id}')}")

    if not context_parts:
        context_parts.append(f"Weekly OEE ranking: {fetch('/oee/weekly-ranking')}")

    # Drop failed fetches rather than passing raw exception text to the LLM
    # as if it were data.
    context_parts = [p for p in context_parts if FETCH_FAILURE_PREFIX not in p]
    if not context_parts:
        return "[No live data could be retrieved for this question.]"

    return "\n".join(context_parts)


def ask_minerva_ai(question: str, plant_id: int = 1) -> str:
    context = gather_context(question, plant_id)
    prompt = build_prompt(question, context)

    try:
        llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0.3)
        response = llm.invoke(prompt)
        return response.content
    except Exception as e:
        return (
            "Minerva AI is currently unavailable. This usually means the "
            "Gemini API key isn't configured or the service is unreachable. "
            f"(Details: {e})"
        )


if __name__ == "__main__":
    test_question = "Why did OEE drop this week and what should I do?"
    answer = ask_minerva_ai(test_question, plant_id=2)
    print(f"Q: {test_question}\n\nA: {answer}")