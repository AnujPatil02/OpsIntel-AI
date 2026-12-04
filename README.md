<div align="center">

<img src="assets/logo.png" alt="OpsIntel AI logo" width="120"/>

# OpsIntel AI
### Manufacturing Operations Intelligence Platform

*OEE Analytics · Quality Intelligence · Energy and Utility · Supply Chain · OT Security Analytics · GenAI Copilot*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL%20%2B%20TimescaleDB-336791?logo=postgresql&logoColor=white)
![MLflow](https://img.shields.io/badge/MLflow-0194E2)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

</div>

---

## Overview

OpsIntel AI is an **analytics and business intelligence platform for manufacturing**. It analyzes what machines have already produced (production, quality, energy, supply chain and OT security data) and turns it into decisions for plant managers, quality analysts, energy managers and supply chain teams.

It is **not** a real-time machine monitoring system. It is the BI layer above the factory floor: what happened yesterday, why, and what to do next.

| At a glance | |
|---|---|
| Data | 32,400 simulated records, 5 plants |
| Database | PostgreSQL + TimescaleDB star schema (Docker) |
| Dashboards | Streamlit analyst dashboard (6 pages) and Power BI executive report |
| ML | Isolation Forest, Prophet, ARIMA, XGBoost, SHAP |
| GenAI | Minerva AI copilot (Gemini) |

> **Data note:** all factory data is simulated by a configurable Python generator (`data_generator/`). No real company data is used.

### Gaps addressed

| Gap | What the platform provides |
|---|---|
| OEE blindness | OEE engine with Availability, Performance and Quality breakdown across plants, lines and shifts |
| Fragmented quality data | First-pass yield, defect Pareto and Cost of Poor Quality (COPQ) in INR |
| Hidden energy waste | Energy per unit, OEE per kWh and energy anomaly detection |
| Supply chain opacity | Supplier scorecards, inventory and stock-out risk analytics |
| OT security blindness | Asset cyber-risk scoring and correlation of security events with OEE losses |

---

## Key Features

| Area | What it does |
|---|---|
| OEE and production | OEE per machine, line and plant; multi-plant and shift benchmarking; downtime by reason code; trends |
| Quality | FPY by SKU, line and shift; defect Pareto; COPQ (scrap + rework) with defect attribution |
| Lean KPIs | Takt time vs cycle time, Little's Law (WIP), SMED changeover analysis |
| Energy and utility | Energy intensity per unit, OEE per kWh, energy anomaly detection, energy and demand forecasting |
| Supply chain | Supplier scorecard, inventory and material availability, demand forecasting |
| Shift and workforce | Shift productivity comparison using anonymized team codes (no individual identification) |
| OT security | Asset risk scoring from firmware age, network exposure and criticality; security events vs OEE Availability |
| SQL analytics | Window functions and CTEs on a star schema (production fact; plant, machine, SKU, shift, date dimensions) in `sql_analytics/queries.sql` |
| Machine learning | Isolation Forest vs Z-score, Prophet vs ARIMA (RMSE, MAE, MAPE), XGBoost forecasting, SHAP, MLflow |
| GenAI copilot | Minerva AI answers natural-language questions using data from the platform's database (Gemini; prompts in `genai/prompt_templates.py`) |
| Dashboards and reports | Streamlit analyst dashboard, Power BI executive dashboard with DAX measures, automated weekly PDF reports |

---

## Screenshots

| Operations Overview | Production Intelligence |
|---|---|
| ![Operations Overview](docs/screenshots/01_operations_overview.png) | ![Production Intelligence](docs/screenshots/02_production_intelligence.png) |

| Quality Intelligence | Energy and Supply Chain |
|---|---|
| ![Quality Intelligence](docs/screenshots/03_quality_intelligence.png) | ![Energy and Supply Chain](docs/screenshots/04_energy_supplychain.png) |

| Security Center | Minerva AI Assistant |
|---|---|
| ![Security Center](docs/screenshots/05_security_center.png) | ![Minerva AI](docs/screenshots/06_genai_assistant.png) |

**Power BI Executive Dashboard**

![Power BI Dashboard](docs/screenshots/07_powerbi.png)

---

## Architecture

```
 Synthetic factory data (Python simulator, YAML config)
                    │
                    ▼
      PostgreSQL + TimescaleDB (Docker)
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
 SQL analytics layer      ML models (scikit-learn, XGBoost,
 (queries.sql)            Prophet, ARIMA, SHAP)
        └───────────┬───────────┘
                    ▼
         FastAPI REST layer (api/)
                    │
     ┌──────────┬───┴──────┬───────────┐
     ▼          ▼          ▼           ▼
 Streamlit   Power BI   Minerva AI   PDF reports
 dashboard   executive  (Gemini)
```

---

## Methodology

| Component | Approach |
|---|---|
| Anomaly detection | Isolation Forest benchmarked against a Z-score baseline |
| Forecasting | Prophet vs ARIMA, evaluated with RMSE, MAE and MAPE |
| Demand and energy | XGBoost regression |
| Explainability | SHAP |
| Experiment tracking | MLflow |

**KPI definitions**

| Metric | Formula |
|---|---|
| Availability | Run time / Planned production time |
| Performance | Actual output rate / Ideal output rate |
| Quality | Good units / Total units |
| OEE | Availability × Performance × Quality |
| First-pass yield | Good units on first inspection / Total units |
| COPQ | Scrap cost + Rework cost |
| Takt time | Available production time / Customer demand |
| WIP (Little's Law) | Throughput rate × Average lead time |
| OEE per kWh | Good units produced / kWh consumed |

**Design decisions**
- Machine IDs repeat across plants, so analytics use a composite key (plant, line, machine) to avoid incorrect joins.
- Shift teams are anonymized; no individual operators are identified.
- The platform analyzes historical production data only, by design.

---

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python |
| Data processing | Pandas, NumPy |
| Database | PostgreSQL + TimescaleDB (Docker Compose) |
| Backend API | FastAPI |
| Dashboards | Streamlit, Plotly, Power BI Desktop |
| Machine learning | scikit-learn, XGBoost, Prophet, statsmodels |
| Explainability and tracking | SHAP, MLflow |
| GenAI | Gemini API |
| Testing | pytest |

---

## Project Structure

```
OpsIntel-AI/
├── api/                        FastAPI application
│   ├── main.py
│   └── routers/                energy, lean_kpi, oee, quality, security, shift, supply_chain
├── assets/                     Logo
├── config/config.yaml
├── dashboard/                  Streamlit app (6 pages)
│   ├── app.py                  Home page: Operations Overview
│   ├── utils.py
│   └── views/                  oee, quality, energy_supply, security_shift, minerva
├── data_generator/
│   ├── factory_config.yaml     Simulation parameters
│   └── simulate_factory.py     Synthetic data generator
├── database/
│   ├── schema.sql
│   ├── db_connection.py
│   └── load_data.py
├── docs/screenshots/           README screenshots
├── genai/
│   ├── minerva.py              Minerva AI logic
│   └── prompt_templates.py
├── ml_models/
│   ├── anomaly_detection.py
│   ├── forecasting_prophet_arima.py
│   ├── demand_energy_forecasting.py
│   ├── shap_explainability.py
│   └── train_models.py
├── notebooks/                  6 Jupyter notebooks
├── powerbi/
│   ├── opsintel_dashboard.pbix
│   └── README.md
├── reports/
│   ├── generate_pdf.py
│   └── output/                 Sample weekly plant PDF reports
├── sql_analytics/
│   ├── queries.sql
│   └── query_runner.py
├── tests/test_kpi_formulas.py
├── docker-compose.yml
├── LICENSE
├── requirements.txt
├── start_opsintel.py           Launcher script
└── .env.example
```

---

## Getting Started

**Prerequisites:** Python 3.10+, Docker Desktop, Git. A free Gemini API key is needed only for Minerva AI. Power BI Desktop (Windows) is needed only to open the `.pbix`.

**1. Clone and set up**

```bash
git clone https://github.com/AnujPatil02/OpsIntel-AI.git
cd OpsIntel-AI
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
```

**2. Configure environment.** Copy `.env.example` to `.env` and add your database credentials and Gemini API key. `.env` is git-ignored; never commit real keys.

```bash
copy .env.example .env         # Windows
# cp .env.example .env         # macOS / Linux
```

**3. Start the database**

```bash
docker compose up -d
```

**4. Generate data and load it.** Run `load_data.py` on an empty database; reset the tables before reloading to avoid duplicate rows.

```bash
python data_generator/simulate_factory.py
python database/load_data.py
```

**5. (Optional) Train and track models**

```bash
python ml_models/train_models.py
mlflow ui --port 5001           # http://127.0.0.1:5001
```

**6. Start the API and dashboard** (separate terminals)

```bash
uvicorn api.main:app --reload                 # http://127.0.0.1:8000/docs
python -m streamlit run dashboard/app.py      # http://localhost:8501
```

**7. (Optional) Reports and tests**

```bash
python reports/generate_pdf.py
pytest
```

**Launcher:** `python start_opsintel.py`

### Troubleshooting

| Problem | Fix |
|---|---|
| Dashboard shows 0 or empty values | The database container is not running or no data is loaded. Run `docker compose ps`, then confirm `production_records` has 32,400 rows. |
| Port 5000 already in use (MLflow) | Run `mlflow ui --port 5001`. Another container or service may already use 5000. |
| Duplicate rows after reloading | Reset the tables before running `load_data.py` again. |

---

## Limitations

- Synthetic data only; model accuracy on real plant data is not claimed.
- Single-machine local deployment; no cloud hosting or authentication layer.
- Minerva AI depends on the Gemini API and its free-tier limits.

---

## Skills Demonstrated

- Dimensional modelling: star schema in PostgreSQL/TimescaleDB for 32,400 records
- Analytical SQL with window functions and CTEs
- Manufacturing KPIs: OEE, FPY, COPQ, Takt time, Little's Law, SMED
- BI dashboards in Power BI (DAX measures) and Streamlit from the same data
- Anomaly detection and forecasting with benchmarked baselines (Isolation Forest vs Z-score, Prophet vs ARIMA)
- Explainable ML (SHAP) and experiment tracking (MLflow)
- REST API design (FastAPI) and LLM integration for natural-language analytics
- Unit testing of KPI formulas with pytest

---

## License

MIT

---

## Author

**Anuj Patil**
Final-year B.E. Computer Science Engineering (IoT and Cybersecurity), University of Mumbai

[GitHub](https://github.com/AnujPatil02) · [LinkedIn](https://www.linkedin.com/in/anuj-patil-094396450/)