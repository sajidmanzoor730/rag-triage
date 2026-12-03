import os
import secrets
from fastapi import HTTPException, Request

def authorize(request: Request, write: bool = False):
    admin = os.getenv("TRIAGE_ADMIN_TOKEN")
    viewer = os.getenv("TRIAGE_VIEWER_TOKEN")
    if not admin and not viewer:
        return
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise HTTPException(403, "Insufficient permissions")
    token = header[7:]
    if admin and secrets.compare_digest(token, admin):
        return
    if viewer and secrets.compare_digest(token, viewer) and not write:
        return
    raise HTTPException(403, "Insufficient permissions")
