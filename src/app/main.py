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
import time
from fastapi import Request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from src import schema

MODEL_PATH = "model.joblib"   # where the notebook saves the model (yes, hard-coded on purpose)
FEATURES = ["tenure_months", "monthly_fee", "contract", "internet_service", "support_calls"]

app = FastAPI(title="AI381 Lab 5 churn API")
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration",
    ["endpoint"]
)

PREDICTION_PROBABILITY = Histogram(
    "churn_prediction_probability",
    "Distribution of churn predictions",
    buckets=(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
)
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
    PREDICTION_PROBABILITY.observe(p)
    return {"churn_probability": round(p, 3)}

@app.middleware("http")
async def collect_metrics(request: Request, call_next):
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        endpoint = request.url.path
        if endpoint != "/metrics":
            REQUEST_COUNT.labels(
                request.method, endpoint, str(status)
            ).inc()
            REQUEST_LATENCY.labels(endpoint).observe(
                time.perf_counter() - start
            )


@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
