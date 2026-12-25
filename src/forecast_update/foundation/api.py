"""Authenticated, read-only governance reporting API."""
from __future__ import annotations

import hmac
import os
import re
from dataclasses import asdict, is_dataclass
from decimal import Decimal
from enum import Enum
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Path as PathParam, Query, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .engine import FoundationEngine
from .models import GovernanceError, NotFoundError
from forecast_update import __version__

_TOKEN = re.compile(r"^[A-Za-z0-9_-]{32,256}$")
_IDENTIFIER = r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,79}$"
_BEARER = HTTPBearer(auto_error=False, scheme_name="ForecastUpdateFoundationBearer")
_BEARER_DEPENDENCY = Depends(_BEARER)


def _safe(value: Any) -> Any:
    """Convert domain values into JSON-safe primitives."""
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return _safe(asdict(value))
    if isinstance(value, dict):
        return {key: _safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_safe(item) for item in value]
    return value


def create_foundation_app(
    engine: FoundationEngine,
    *,
    api_token: str | None = None,
) -> FastAPI:
    """Require a high-entropy bearer token for governance data routes.

    Prefer FORECAST_UPDATE_FOUNDATION_API_TOKEN from a deployment secret
    manager. Previous 0.2.x variable names remain accepted during migration.
    The API fails closed when no token is supplied. Health is public and
    intentionally returns no application or governance data.
    """
    if api_token is None:
        api_token = os.environ.get("FORECAST_UPDATE_FOUNDATION_API_TOKEN")
    if api_token is None:
        api_token = os.environ.get("FORECAST_QUALITY_ENGINE_FOUNDATION_API_TOKEN")
    if api_token is None:
        api_token = os.environ.get("TIMBER_FOUNDATION_API_TOKEN")
    if api_token is not None and (
        not isinstance(api_token, str) or not _TOKEN.fullmatch(api_token)
    ):
        raise ValueError("api_token must contain 32-256 URL-safe characters")

    def require_token(
        credentials: HTTPAuthorizationCredentials | None = _BEARER_DEPENDENCY,
    ) -> None:
        if api_token is None:
            raise HTTPException(503, "reporting API authentication is not configured")
        if (
            credentials is None
            or credentials.scheme.lower() != "bearer"
            or not hmac.compare_digest(credentials.credentials, api_token)
        ):
            raise HTTPException(
                401,
                "authentication required",
                headers={"WWW-Authenticate": "Bearer"},
            )

    app = FastAPI(
        title="Forecast Update | Governance reports",
        version=__version__,
        description="Authenticated read-only reporting; not a banking or payment API.",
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

    @app.get("/health")
    def health():
        return {
            "status": "ok",
            "service": "forecast-update-foundation",
            "version": __version__,
        }

    @app.get("/programmes/{program_id}/report", dependencies=[Depends(require_token)])
    def report(
        program_id: str = PathParam(min_length=1, max_length=80, pattern=_IDENTIFIER),
    ):
        try:
            return _safe(engine.programme_report(program_id))
        except NotFoundError as exc:
            raise HTTPException(404, "record not found") from exc
        except GovernanceError as exc:
            raise HTTPException(400, "request rejected by governance policy") from exc

    @app.get("/proposals/{proposal_id}", dependencies=[Depends(require_token)])
    def proposal(
        proposal_id: str = PathParam(min_length=1, max_length=80, pattern=_IDENTIFIER),
    ):
        try:
            return _safe(engine.get_proposal(proposal_id))
        except NotFoundError as exc:
            raise HTTPException(404, "record not found") from exc
        except GovernanceError as exc:
            raise HTTPException(400, "request rejected by governance policy") from exc

    @app.get("/audit/verification", dependencies=[Depends(require_token)])
    def verification():
        return _safe(engine.verify_audit_chain())

    @app.get("/audit/events", dependencies=[Depends(require_token)])
    def events(
        limit: int = Query(default=100, ge=1, le=1000),
        offset: int = Query(default=0, ge=0, le=1_000_000_000),
    ):
        try:
            return _safe(engine.list_audit_events(limit=limit, offset=offset))
        except GovernanceError as exc:
            raise HTTPException(400, "invalid audit page") from exc

    return app
