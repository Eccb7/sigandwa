"""Access control for endpoints that change data or run queries."""

import secrets
from typing import Optional

from fastapi import Header, HTTPException

from app.config import settings


def require_admin(x_admin_key: Optional[str] = Header(None)) -> None:
    """Demand the X-Admin-Key header. Without ADMIN_API_KEY in the settings, refuse everyone."""
    if not settings.ADMIN_API_KEY:
        raise HTTPException(status_code=403, detail="Disabled: set ADMIN_API_KEY to enable this")
    if not secrets.compare_digest((x_admin_key or "").encode(), settings.ADMIN_API_KEY.encode()):
        raise HTTPException(status_code=401, detail="Missing or wrong X-Admin-Key")
