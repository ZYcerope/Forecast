from __future__ import annotations

import hmac
import json
import os
import re
from typing import Any

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field

from ._version import __version__


_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_-]{32,256}$")
_BEARER = HTTPBearer(auto_error=False, scheme_name="ForecastUpdateForecastBearer")


class ForecastRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    horizon: int = Field(ge=1, le=10000, strict=True)
    future_features: list[dict[str, Any]] | None = Field(default=None, max_length=10000)


def create_forecasting_app(
    forecaster,
    *,
    api_token: str | None = None,
    max_horizon: int = 3650,
) -> FastAPI:
    if not callable(getattr(forecaster, "forecast", None)):
        raise TypeError("forecaster must expose a forecast method")
    if isinstance(max_horizon, bool) or not isinstance(max_horizon, int) or not 1 <= max_horizon <= 10000:
        raise ValueError("max_horizon must be an integer between 1 and 10000")
    if api_token is not None and (
        not isinstance(api_token, str) or not _TOKEN_PATTERN.fullmatch(api_token)
    ):
        raise ValueError("api_token must contain 32-256 URL-safe characters")

    def require_token(
        credentials: HTTPAuthorizationCredentials | None = Depends(_BEARER),
    ) -> None:
        expected = api_token
        if expected is None:
            expected = os.environ.get("FORECAST_UPDATE_FORECAST_API_TOKEN")
        if expected is None or not _TOKEN_PATTERN.fullmatch(expected):
            raise HTTPException(503, "forecast API authentication is not configured")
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

    app = FastAPI(
        title="Forecast Update | Future forecasting API",
        version=__version__,
        description="Authenticated inference API backed by a loaded native model artifact.",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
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

    @app.exception_handler(RequestValidationError)
    async def sanitize_validation_errors(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        detail = [
            {
                "type": str(error.get("type", "value_error")),
                "loc": [str(part) for part in error.get("loc", ())],
                "msg": str(error.get("msg", "Request validation failed")),
            }
            for error in exc.errors()
        ]
        return JSONResponse(status_code=422, content={"detail": detail})

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "forecast-update-future-forecasting"}

    @app.get("/metadata", dependencies=[Depends(require_token)])
    def metadata():
        return {
            "project": "forecast-update",
            "version": __version__,
            "model": str(getattr(forecaster, "model_name", "loaded")),
            "frequency": str(getattr(forecaster, "frequency", "unknown")),
            "feature_columns": list(getattr(forecaster, "feature_columns", ())),
            "maximum_horizon": max_horizon,
            "interval_radius": getattr(forecaster, "interval_radius", None),
            "production_model_loaded": True,
        }

    @app.post("/forecast", dependencies=[Depends(require_token)])
    def forecast(request: ForecastRequest):
        if request.horizon > max_horizon:
            raise HTTPException(422, f"horizon exceeds the configured maximum of {max_horizon}")
        future = None
        if request.future_features is not None:
            try:
                future = pd.DataFrame(request.future_features)
            except (TypeError, ValueError) as exc:
                raise HTTPException(422, "future_features must be a list of records") from exc
        try:
            result = forecaster.forecast(
                request.horizon,
                future_features=future,
            )
        except (TypeError, ValueError) as exc:
            raise HTTPException(422, str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(503, "forecast model could not produce a valid result") from exc
        records = json.loads(result.to_json(orient="records", date_format="iso"))
        return {
            "project": "forecast-update",
            "version": __version__,
            "model": getattr(forecaster, "model_name", "loaded"),
            "frequency": getattr(forecaster, "frequency", None),
            "horizon": request.horizon,
            "interval_alpha": getattr(forecaster, "interval_alpha", None),
            "interval_radius": getattr(forecaster, "interval_radius", None),
            "forecast": records,
        }

    return app


__all__ = ["ForecastRequest", "create_forecasting_app"]
