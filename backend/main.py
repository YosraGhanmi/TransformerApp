
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel,Field
from .crud import save_result
from .database import SessionLocal
from .models import CalculationResult
from fastapi import Request


app = FastAPI()


# 🔷 Modèle des données reçues depuis l'application Streamlit
class Result(BaseModel):
    client:str
    project_name: str
    copper_mass_kg: float
    efficiency: float
    cost_15y: float
    losses_total: float
    type:str
    installation:str
    power_kva:float
    primary_voltage:float
    secondary_voltage:float
    transformer_type:str
    winding_material:str
    b_max:float
    u2_phase:float

# ✅ Route POST pour enregistrer un nouveau résultat
@app.post("/save/")
async def save(request: Request):
    try:
        raw_body = await request.body()
        print("🟠 Corps brut reçu :", raw_body.decode())

        data = await request.json()
        result = Result(**data)
        print("📥 Données validées :", result.dict())

        #save_result(result.dict())
        save_result(result.dict())
        return {"status": "ok"}
    except Exception as e:
        print("❌ Erreur dans /save/ :", e)
        # NE PAS utiliser `result` ici car il pourrait ne pas être défini
        raise HTTPException(status_code=500, detail=str(e))


# ✅ Route GET pour afficher les résultats existants
@app.get("/results/")
def get_results():
    try:
        with SessionLocal() as db:
            results = db.query(CalculationResult).order_by(CalculationResult.id.desc()).all()
            print(f"🧾 Résultats trouvés : {len(results)}")
            return [
                {
                    "id": r.id,
                    "project_name": r.project_name,
                    "copper_mass_kg": r.copper_mass_kg,
                    "efficiency": r.efficiency,
                    "cost_15y": r.cost_15y,
                    "losses_total": r.losses_total
                } for r in results
            ]
    except Exception as e:
        print("❌ Erreur dans /results/ :", e)
        raise HTTPException(status_code=500, detail=str(e))

