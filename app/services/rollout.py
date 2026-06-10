from __future__ import annotations
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models import Release
from app.schemas import ReleaseCreate

CANARY_WEIGHTS = [5, 20, 50, 100]

def create_release(db: Session, request: ReleaseCreate) -> Release:
    release = Release(**request.model_dump(), status="CREATED", current_weight=0)
    db.add(release)
    db.commit()
    db.refresh(release)
    return release

def advance_release(db: Session, release: Release) -> Release:
    if release.status in {"PROMOTED", "ROLLED_BACK"}:
        raise HTTPException(status_code=409, detail=f"Release is already {release.status}")
    if release.last_recommendation == "ROLLBACK":
        raise HTTPException(status_code=409, detail="A failed analysis requires rollback")
    if release.strategy == "blue-green":
        release.current_weight = 100
    else:
        release.current_weight = next((weight for weight in CANARY_WEIGHTS if weight > release.current_weight), 100)
    release.status = "IN_PROGRESS"
    release.last_recommendation = None
    db.commit()
    db.refresh(release)
    return release

def promote_release(db: Session, release: Release) -> Release:
    if release.status == "ROLLED_BACK":
        raise HTTPException(status_code=409, detail="Rolled-back releases cannot be promoted")
    if release.current_weight < 100:
        raise HTTPException(status_code=409, detail="Release must reach 100% traffic before promotion")
    if release.last_recommendation not in {"PROMOTE", "ADVANCE"}:
        raise HTTPException(status_code=409, detail="A passing analysis is required before promotion")
    release.status = "PROMOTED"
    db.commit()
    db.refresh(release)
    return release

def rollback_release(db: Session, release: Release) -> Release:
    release.status = "ROLLED_BACK"
    release.current_weight = 0
    release.last_recommendation = "ROLLBACK"
    db.commit()
    db.refresh(release)
    return release
