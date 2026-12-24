"""Local FastAPI demonstration API; production hardening is deployment-specific."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
import numpy as np

from . import __version__

app = FastAPI(title="timber inference demo", version=__version__)

class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    values: dict[str, float]

class BatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rows: list[PredictionRequest] = Field(min_length=1, max_length=256)

@app.get("/health")
def health():
    return {"status": "ok", "service": "timber"}

@app.get("/metadata")
def metadata():
    return {
        "project": "timber",
        "version": __version__,
        "maintainer": "ZYcerope",
        "runtime": "python",
    }

@app.post("/predict")
def predict(request: PredictionRequest):
    if not request.values or not np.isfinite(list(request.values.values())).all():
        raise HTTPException(422, "features must be non-empty finite numbers")
    # Transparent demo fallback. Replace with a loaded, schema-verified model artifact.
    score = float(np.mean(list(request.values.values())))
    return {"prediction": score, "model": "demo-mean", "production_model_loaded": False}

@app.post("/predict/batch")
def predict_batch(request: BatchRequest):
    return {"predictions": [predict(row)["prediction"] for row in request.rows]}
