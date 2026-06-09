import logging

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("user_actions")


class UserActionLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        auth_header = request.headers.get("Authorization", "anonymous")
        username = "anonymous"
        if auth_header.startswith("Bearer "):
            username = auth_header[7:27] + "..."

        response = await call_next(request)

        logger.info(
            "user_action | method=%s path=%s status=%s user=%s client=%s",
            request.method,
            request.url.path,
            response.status_code,
            username,
            request.client.host if request.client else "unknown",
        )
        return response
