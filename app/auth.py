"""FastAPI dependency for Bearer token authentication."""

from fastapi import Header, HTTPException
from fastapi.security.utils import get_authorization_scheme_param

from app import config
from app.logger import get_logger

logger = get_logger(__name__)


async def verify_token(authorization: str | None = Header(default=None)) -> None:
    """Verify the Bearer token from the Authorization header.

    Skips the check when DEBUG=true and API_TOKEN is not set.
    Raises HTTP 401 if the token is missing or does not match API_TOKEN.
    """
    if config.DEBUG and not config.API_TOKEN:
        return

    scheme, token = get_authorization_scheme_param(authorization or "")

    if not authorization or scheme.lower() != "bearer" or not token:
        logger.warning("Missing or malformed Authorization header")
        raise HTTPException(status_code=401, detail="Invalid or missing API token")

    if token != config.API_TOKEN:
        logger.warning("Invalid API token provided")
        raise HTTPException(status_code=401, detail="Invalid or missing API token")
