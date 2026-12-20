from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from scipy import sparse
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="FairPrice")
modele = joblib.load(ROOT / "FairPrice_modele.joblib")
imp_num, imp_cat, enc, scaler, cats, nums = joblib.load(ROOT / "FairPrice_pretraitement.joblib")

class Voiture(BaseModel):
    year: int = Field(ge=1900, le=2027)
    listing_year: int = Field(ge=1900, le=2027)
    odometer: float = Field(ge=0, le=1000000)
    manufacturer: str
    model: str
    condition: str = "inconnue"
    cylinders: str = "inconnue"
    fuel: str = "inconnue"
    title_status: str = "inconnue"
    transmission: str = "inconnue"
    drive: str = "inconnue"
    type: str = "inconnue"
    paint_color: str = "inconnue"
    state: str = "inconnue"

@app.get("/", response_class=HTMLResponse)
def accueil():
    return (ROOT / "index.html").read_text(encoding="utf-8")

@app.post("/predict")
def predict(voiture: Voiture):
    data = voiture.model_dump()
    age = data.pop("listing_year") - data["year"]
    if not 0 <= age <= 100:
        raise HTTPException(422, "Âge du véhicule invalide")
    data["vehicle_age"] = age
    df = pd.DataFrame([data])
    # Même ordre et mêmes transformations que pendant l'entraînement
    a = scaler.transform(imp_num.transform(df[nums]))
    b = enc.transform(imp_cat.transform(df[cats]))
    X = sparse.hstack([a, b], format="csr")
    prix = float(modele.predict(X)[0])
    return {"prix_estime_usd": round(prix, 2)}
