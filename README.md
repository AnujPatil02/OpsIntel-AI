# OpsIntel AI

**Enterprise Manufacturing Intelligence and Analytics Suite**

OEE Analytics | Production BI | Quality Intelligence | Energy and Utility | Supply Chain | OT Security Analytics | GenAI Copilot

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B)
![Power BI](https://img.shields.io/badge/BI-Power%20BI-F2C811)
![PostgreSQL](https://img.shields.io/badge/DB-PostgreSQL%20%2B%20TimescaleDB-336791)
![MLflow](https://img.shields.io/badge/MLOps-MLflow-0194E2)

---

## 1. Overview

OpsIntel AI is an **analytics and business intelligence platform for manufacturing**. It analyzes what machines have already produced (production, quality, energy, supply chain and OT security data) and turns it into decisions for plant managers, quality analysts, energy managers and supply chain teams.

It is **not** a real-time machine monitoring system. It is the BI layer that sits above the factory floor: "what happened yesterday, why, and what should we do next".

**Data note:** all factory data is **simulated** with a configurable Python generator (`data_generator/`). No real company data is used.

---

## 2. Problem Statement

Factories generate large volumes of data every shift, yet decisions are still often made from end-of-shift Excel sheets and disconnected systems. This project addresses five gaps:

| Gap | What the platform provides |
|---|---|
| OEE blindness | Unified OEE engine with Availability, Performance and Quality decomposition across plants, lines and shifts |
| Fragmented quality data | First-pass yield, defect Pareto and Cost of Poor Quality (COPQ) in INR |
| Hidden energy waste | Energy per unit, OEE per kWh and energy anomaly detection |
| Supply chain opacity | Supplier scorecards, inventory and stock-out risk analytics |
| OT security blindness | Asset cyber-risk scoring and correlation of security events with OEE losses |

A GenAI copilot (**PlantGPT**) answers natural-language questions on top of this data, and PDF reports are generated automatically.

---

## 3. Key Features

### OEE and Production Intelligence
- OEE per machine, line and plant: `OEE = Availability x Performance x Quality`
- Multi-plant benchmarking and shift-wise comparison
- Downtime tracking by reason code
- Historical OEE trends

### Quality Intelligence
- First-pass yield (FPY) by SKU, line and shift
- Defect Pareto analysis
- Cost of Poor Quality: scrap cost plus rework cost, with defect-type attribution
- Methodology documented in `notebooks/04_copq_methodology.ipynb`

### Lean KPIs
- Takt time vs cycle time
- Little's Law (WIP)
- SMED changeover analysis
- Methodology documented in `notebooks/05_lean_kpi_computation.ipynb`

### Energy and Utility Analytics
- Energy consumption and energy intensity per unit
- OEE per kWh
- Energy anomaly detection
- Energy and demand forecasting

### Supply Chain Analytics
- Supplier performance scorecard
- Inventory and material availability analysis
- Demand forecasting

### Shift and Workforce Analytics
- Shift productivity comparison
- Anonymized team-level performance (no individual-level identification)

### OT Security Analytics
- Asset risk scoring from firmware age, network exposure and criticality
- Security event analysis correlated with OEE Availability
- Methodology documented in `notebooks/06_ot_risk_scoring.ipynb`

### Machine Learning
- **Anomaly detection:** Isolation Forest compared with a Z-score baseline (`notebooks/01_anomaly_detection_benchmark.ipynb`)
- **Forecasting:** Prophet compared with ARIMA, evaluated with RMSE, MAE and MAPE (`notebooks/02_forecasting_benchmark.ipynb`)
- **Demand and energy forecasting** with XGBoost
- **Explainability** with SHAP
- **Experiment tracking** with MLflow

### SQL Analytics
- Analytical queries using window functions and CTEs on the manufacturing database
- Query showcase in `notebooks/03_sql_analytics_showcase.ipynb`
- Queries stored in `sql_analytics/queries.sql`

### GenAI Copilot (PlantGPT)
- Natural-language questions about plant performance, answered from live database data
- Built with Gemini; prompts are managed in `genai/prompt_templates.py`
- Available as a view inside the Streamlit dashboard

### Dashboards and Reports
- **Streamlit** analyst dashboard (OEE, Quality, Energy and Supply Chain, Security and Shift, PlantGPT)
- **Power BI** executive dashboard (`powerbi/opsintel_dashboard.pbix`)
- **PDF reports** generated with Python (`reports/`)

---

## 4. System Architecture

```
 Synthetic factory data (Python simulator, YAML config)
                    |
                    v
      PostgreSQL + TimescaleDB (Docker)
                    |
        +-----------+-----------------------------+
        |                                         |
        v                                         v
 SQL analytics layer                      ML models (scikit-learn,
 (queries.sql, query_runner.py)           XGBoost, Prophet, ARIMA, SHAP)
        |                                         |
        +--------------------+--------------------+
                             v
                  FastAPI REST layer (api/)
                             |
     +-----------+-----------+------------+-------------+
     v           v                        v             v
 Streamlit   Power BI               PlantGPT (Gemini)  PDF reports
 dashboard   executive view         natural-language   (ReportLab-style
                                    copilot            generation)
```

---

## 5. Tech Stack

| Area | Tools |
|---|---|
| Language | Python |
| Data processing | Pandas, NumPy |
| Database | PostgreSQL + TimescaleDB, run via Docker Compose |
| Backend API | FastAPI |
| Dashboards | Streamlit, Plotly, Power BI Desktop |
| Machine learning | scikit-learn (Isolation Forest), XGBoost, Prophet, statsmodels (ARIMA) |
| Explainability | SHAP |
| Experiment tracking | MLflow |
| GenAI | Gemini API |
| Reporting | Python PDF generation |
| Testing | pytest |
| Notebooks | Jupyter |

---

## 6. Project Structure

```
opsintel-ai/
|-- api/                      FastAPI application
|   |-- main.py
|   `-- routers/              energy, lean_kpi, oee, quality, security, shift, supply_chain
|-- config/
|   `-- config.yaml
|-- dashboard/                Streamlit app
|   |-- app.py
|   |-- utils.py
|   `-- views/                oee, quality, energy_supply, security_shift, plantgpt
|-- data_generator/
|   |-- factory_config.yaml   Simulation parameters
|   `-- simulate_factory.py   Synthetic data generator
|-- database/
|   |-- schema.sql
|   |-- db_connection.py
|   `-- load_data.py
|-- genai/
|   |-- plantgpt.py
|   `-- prompt_templates.py
|-- ml_models/
|   |-- anomaly_detection.py
|   |-- forecasting_prophet_arima.py
|   |-- demand_energy_forecasting.py
|   |-- shap_explainability.py
|   `-- train_models.py
|-- notebooks/                6 Jupyter notebooks (see section 8)
|-- powerbi/
|   |-- opsintel_dashboard.pbix
|   `-- README.md
|-- reports/
|   |-- generate_pdf.py
|   `-- output/               Sample weekly plant PDF reports
|-- sql_analytics/
|   |-- queries.sql
|   `-- query_runner.py
|-- tests/
|   `-- test_kpi_formulas.py
|-- docker-compose.yml
|-- requirements.txt
`-- .env.example
```

---

## 7. Getting Started

### Prerequisites
- Python 3.10 or higher
- Docker Desktop (for PostgreSQL + TimescaleDB)
- Git
- A free Gemini API key (only needed for PlantGPT)
- Power BI Desktop (Windows only, only to open the `.pbix`)

### Step 1: Clone and set up the environment

```bash
git clone https://github.com/YOUR_USERNAME/OpsIntel-AI.git
cd OpsIntel-AI

python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### Step 2: Configure environment variables

Copy `.env.example` to `.env` and fill in your own values (database credentials, Gemini API key).

```bash
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env
```

`.env` is git-ignored. Never commit real keys.

### Step 3: Start the database

```bash
docker compose up -d
```

### Step 4: Generate the data and load it into the database

```bash
python data_generator/simulate_factory.py
python database/load_data.py
```

Run `load_data.py` on an empty database. To reload, reset the tables first to avoid duplicate rows.

### Step 5: (Optional) Train and track the ML models

```bash
python ml_models/train_models.py
mlflow ui
```

MLflow opens at http://127.0.0.1:5000.

### Step 6: Start the API

```bash
uvicorn api.main:app --reload
```

Interactive API docs: http://127.0.0.1:8000/docs

### Step 7: Start the Streamlit dashboard

```bash
python -m streamlit run dashboard/app.py
```

### Step 8: (Optional) Generate PDF reports and run tests

```bash
python reports/generate_pdf.py
pytest
```
python start_opsintel.py
---

## 8. Notebooks

| Notebook | Topic |
|---|---|
| `01_anomaly_detection_benchmark.ipynb` | Isolation Forest vs Z-score |
| `02_forecasting_benchmark.ipynb` | Prophet vs ARIMA (RMSE, MAE, MAPE) |
| `03_sql_analytics_showcase.ipynb` | Window function and CTE queries with business interpretation |
| `04_copq_methodology.ipynb` | Cost of Poor Quality calculation |
| `05_lean_kpi_computation.ipynb` | Takt time, Little's Law, SMED |
| `06_ot_risk_scoring.ipynb` | OT asset cyber-risk scoring |

---

## 9. Key Formulas

| Metric | Formula |
|---|---|
| Availability | Run time / Planned production time |
| Performance | Actual output rate / Ideal output rate |
| Quality | Good units / Total units |
| OEE | Availability x Performance x Quality |
| First-pass yield | Good units on first inspection / Total units |
| COPQ | Scrap cost + Rework cost |
| Takt time | Available production time / Customer demand |
| WIP (Little's Law) | Throughput rate x Average lead time |
| OEE per kWh | Good units produced / kWh consumed |

---

## 10. Screenshots

Add your screenshots to `docs/screenshots/` and reference them here, for example:

```markdown
![OEE Dashboard](docs/screenshots/oee_dashboard.png)
![Quality and COPQ](docs/screenshots/quality_copq.png)
![PlantGPT](docs/screenshots/plantgpt.png)
![Power BI](docs/screenshots/powerbi_dashboard.png)
```

---

## 11. Design Notes

- Machine IDs are not unique across the whole factory, so analytics use a composite key (plant, line, machine) to avoid incorrect joins.
- Data is simulated, so insights show the **methodology**, not real plant results.
- Anonymized shift-team codes are used instead of individual operator identities.
- The platform is deliberately separate from real-time monitoring. It analyzes historical production data only.

---

## 12. Limitations

- Synthetic data only; model accuracy on real plant data is not claimed.
- Single-machine local deployment; no cloud deployment or authentication layer.
- PlantGPT depends on the Gemini API and its free-tier limits.

---

## 13. Skills Demonstrated

- Analytical SQL (window functions, CTEs) on a manufacturing schema
- Manufacturing domain KPIs: OEE, FPY, COPQ, Takt time, Little's Law, SMED
- Anomaly detection and time-series forecasting with benchmarked comparisons
- Explainable ML (SHAP) and experiment tracking (MLflow)
- REST API design with FastAPI
- Dashboarding in both Streamlit and Power BI
- LLM integration for natural-language analytics and automated reporting
- Unit testing of KPI formulas

---

## 14. Author

**Anuj**
Final-year Computer Science Engineering student, India
Focus: Industry 4.0, smart manufacturing analytics, data analytics and AI

- GitHub: https://github.com/YOUR_USERNAME
- LinkedIn: https://www.linkedin.com/in/YOUR_PROFILE
- Email: your_email@example.com

---

## 15. License

Add a license of your choice (for example MIT) via **Add file > Create new file > LICENSE** on GitHub.