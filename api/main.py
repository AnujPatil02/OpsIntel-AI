from fastapi import FastAPI
from api.routers import oee, quality, energy, supply_chain, security, shift, lean_kpi

app = FastAPI(title="OpsIntel AI API", version="1.0")

app.include_router(oee.router, prefix="/oee", tags=["OEE"])
app.include_router(quality.router, prefix="/quality", tags=["Quality"])
app.include_router(energy.router, prefix="/energy", tags=["Energy"])
app.include_router(supply_chain.router, prefix="/supply-chain", tags=["Supply Chain"])
app.include_router(security.router, prefix="/security", tags=["Security"])
app.include_router(shift.router, prefix="/shift", tags=["Shift"])
app.include_router(lean_kpi.router, prefix="/lean", tags=["Lean KPI"])

@app.get("/")
def root():
    return {"status": "OpsIntel AI API running"}