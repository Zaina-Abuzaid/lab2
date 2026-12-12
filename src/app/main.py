"""Lab 1 FastAPI skeleton: serves the model you saved from the notebook.

Run it by hand (this is Round 1 of the race):
    uvicorn app.main:app --port 8000
Then send predictions with curl (see sample_request.json).
"""
import json

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

from src import schema

MODEL_PATH = "model.joblib"   # where the notebook saves the model (yes, hard-coded on purpose)
FEATURES = ["tenure_months", "monthly_fee", "contract", "internet_service", "support_calls"]

app = FastAPI(title="AI381 Lab 5 churn API")
model = joblib.load(MODEL_PATH)
try:
    with open("metadata.json", "r") as f:
        metadata = json.load(f)
except FileNotFoundError:
    metadata = {"model_version": "local"}

class CustomerInput(BaseModel):
    tenure_months: int = Field(ge=0)
    monthly_fee: float = Field(ge=0)
    contract: str
    internet_service: str
    support_calls: int = Field(ge=0)

@app.get("/health")
def health():
   return {
    "status": "ok",
    "model_version": metadata["model_version"],
    "mlflow_run_id": metadata.get("mlflow_run_id")
}


@app.post("/predict")
def predict(customer: CustomerInput):
    X = schema.validate(pd.DataFrame([customer.model_dump()]), need_target=False)
    expected_columns = model.feature_names_in_ if hasattr(model, "feature_names_in_") else model.named_steps["preprocessor"].feature_names_in_
    if "monthly_charges" in expected_columns:
        X = X.rename(columns={"monthly_fee": "monthly_charges"})
    p = float(model.predict_proba(X)[0, 1])
    return {"churn_probability": round(p, 3)}
