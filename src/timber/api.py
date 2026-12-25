"""Authenticated local inference demonstration API.

The demonstration uses a transparent mean baseline. It does not load a
trained production model and must never be described as production inference.
"""
from __future__ import annotations

import hmac
import math
import os
import re

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, field_validator

from . import __version__

_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_-]{32,256}$")
_MAX_FEATURES = 512
_MAX_FEATURE_NAME = 80
_MAX_BATCH_ROWS = 256
_BEARER = HTTPBearer(auto_error=False, scheme_name="ForecastUpdateBearer")
_BEARER_DEPENDENCY = Depends(_BEARER)

app = FastAPI(
    title="Forecast Update | Inference demonstration",
    version=__version__,
    description="Authenticated local mean-baseline demonstration; no production model is loaded.",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    values: dict[str, FiniteFloat] = Field(min_length=1, max_length=_MAX_FEATURES)

    @field_validator("values")
    @classmethod
    def validate_feature_names(cls, values: dict[str, float]) -> dict[str, float]:
        for name in values:
            if (
                not isinstance(name, str)
                or not name.strip()
                or len(name) > _MAX_FEATURE_NAME
                or not name.isprintable()
            ):
                raise ValueError("feature names must be printable strings of 1-80 characters")
        return values


class BatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rows: list[PredictionRequest] = Field(min_length=1, max_length=_MAX_BATCH_ROWS)


def require_api_token(
    credentials: HTTPAuthorizationCredentials | None = _BEARER_DEPENDENCY,
) -> None:
    """Read credentials at request time, compare in constant time, and fail closed."""
    expected = os.environ.get("FORECAST_UPDATE_API_TOKEN")
    if expected is None:
        expected = os.environ.get("FORECAST_QUALITY_ENGINE_API_TOKEN")
    if expected is None:
        expected = os.environ.get("TIMBER_API_TOKEN")
    if expected is None or not _TOKEN_PATTERN.fullmatch(expected):
        raise HTTPException(503, "inference API authentication is not configured")
    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not hmac.compare_digest(credentials.credentials, expected)
    ):
        raise HTTPException(
            401,
            "authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )


@app.exception_handler(RequestValidationError)
async def sanitize_validation_errors(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Return safe validation metadata without echoing untrusted input values.

    Pydantic error records can contain NaN/Infinity or arbitrarily large
    submitted values. Echoing those objects can produce invalid JSON and
    disclose feature data. Only stable validation metadata is returned.
    """
    detail = [
        {
            "type": str(error.get("type", "value_error")),
            "loc": [str(part) for part in error.get("loc", ())],
            "msg": str(error.get("msg", "Request validation failed")),
        }
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    )
    return response


@app.get("/health")
def health():
    return {"status": "ok", "service": "forecast-update"}


@app.get("/metadata")
def metadata():
    return {
        "project": "forecast-update",
        "version": __version__,
        "maintainer": "ZYcerope",
        "runtime": "python",
        "model_loaded": False,
    }


def _score(request: PredictionRequest) -> float:
    """Compute a documented demo mean and reject arithmetic overflow."""
    try:
        score = math.fsum(float(value) for value in request.values.values()) / len(
            request.values
        )
    except (OverflowError, ValueError) as exc:
        raise HTTPException(422, "feature values exceed the supported numeric range") from exc
    if not math.isfinite(score):
        raise HTTPException(422, "feature aggregate must be finite")
    return float(score)


@app.post("/predict", dependencies=[Depends(require_api_token)])
def predict(request: PredictionRequest):
    return {
        "prediction": _score(request),
        "model": "demo-mean",
        "production_model_loaded": False,
    }


@app.post("/predict/batch", dependencies=[Depends(require_api_token)])
def predict_batch(request: BatchRequest):
    return {
        "predictions": [_score(row) for row in request.rows],
        "model": "demo-mean",
        "production_model_loaded": False,
    }
