from __future__ import annotations
from dataclasses import dataclass
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

@dataclass(frozen=True)
class Actor:
    username: str
    role: str

TOKENS = {
    "admin-demo-token": Actor("platform-admin", "admin"),
    "release-demo-token": Actor("release-engineer", "release-engineer"),
    "viewer-demo-token": Actor("sre-viewer", "viewer"),
}

bearer = HTTPBearer(auto_error=False)

def get_actor(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Actor:
    if not credentials or credentials.credentials not in TOKENS:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid demo bearer token")
    return TOKENS[credentials.credentials]

def require_roles(*allowed_roles: str):
    def dependency(actor: Actor = Depends(get_actor)) -> Actor:
        if actor.role not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Role is not authorized for this action")
        return actor
    return dependency
