"""One shared password protects the API when it is reachable from the internet."""

import hashlib
import hmac
import os

from fastapi import Request
from fastapi.responses import JSONResponse


def media_key(meeting_id: str) -> str:
    """Video tags cannot send headers, so each file gets its own key for the URL."""
    secret = os.getenv("APP_PASSWORD", "")
    return hmac.new(secret.encode(), meeting_id.encode(), hashlib.sha256).hexdigest()


def same(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode(), b.encode())


async def require_password(request: Request, call_next):
    path = request.url.path
    password = os.getenv("APP_PASSWORD", "")
    open_path = (request.method == "OPTIONS" or not path.startswith("/api/")
                 or path == "/api/health")
    if not open_path:
        if not password:
            # A forwarded request came through a tunnel: never serve it unprotected.
            if "x-forwarded-for" in request.headers:
                return JSONResponse({"detail": "Set APP_PASSWORD on the server."}, 503)
        elif path.endswith("/media"):
            meeting_id = path.split("/")[-2]
            if not same(request.query_params.get("key", ""), media_key(meeting_id)):
                return JSONResponse({"detail": "Not allowed."}, 401)
        elif not same(request.headers.get("x-app-password", ""), password):
            return JSONResponse({"detail": "Wrong or missing password."}, 401)
    return await call_next(request)
