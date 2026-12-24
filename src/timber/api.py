"""Local inference demo with bounded inputs and fail-closed bearer authentication."""
from __future__ import annotations

import hmac
import math
import os
import re
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, field_validator

from . import __version__

_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_-]{32,256}$")
_MAX_FEATURES = 512
_MAX_FEATURE_NAME = 80
_MAX_BATCH_ROWS = 256
_BEARER = HTTPBearer(auto_error=False, scheme_name="TimberBearerToken")
_BEARER_DEPENDENCY = Depends(_BEARER)

app = FastAPI(
    title="Timber inference demo",
    version=__version__,
    description="Local mean-baseline demonstration. No production model is loaded.",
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
    """Read the token at request time so deployments can inject secrets securely."""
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


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    content_length = request.headers.get("content-length")
    if content_length is not None:
        try:
            declared_length = int(content_length)
        except ValueError:
            return HTTPException(400, "invalid content length")
        if declared_length < 0 or declared_length > 1_048_576:
            return HTTPException(413, "request body is too large")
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
    return {"status": "ok", "service": "timber"}


@app.get("/metadata")
def metadata():
    return {
        "project": "timber",
        "version": __version__,
        "maintainer": "ZYcerope",
        "runtime": "python",
        "model_loaded": False,
    }


def _score(request: PredictionRequest) -> float:
    """Compute the documented demo baseline and reject arithmetic overflow."""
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
