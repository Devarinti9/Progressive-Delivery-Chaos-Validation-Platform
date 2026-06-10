from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import AnalysisRun, AuditEvent, ChaosExperiment, Release
from app.schemas import AnalysisInput, AnalysisView, ChaosComplete, ChaosExperimentCreate, ChaosExperimentView, ReleaseCreate, ReleaseView
from app.security import Actor, get_actor, require_roles
from app.services.analysis import evaluate_release
from app.services.audit import record_event
from app.services.chaos import complete_experiment, create_experiment, start_experiment
from app.services.metrics import metrics
from app.services.rollout import advance_release, create_release, promote_release, rollback_release

router = APIRouter()

def get_release_or_404(db: Session, release_id: int) -> Release:
    release = db.get(Release, release_id)
    if not release:
        raise HTTPException(status_code=404, detail="Release not found")
    return release

def get_experiment_or_404(db: Session, experiment_id: int) -> ChaosExperiment:
    experiment = db.get(ChaosExperiment, experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Chaos experiment not found")
    return experiment

@router.get("/health")
def health():
    return {"status": "ok", "service": "progressive-delivery-chaos-validation-platform"}

@router.get("/metrics")
def platform_metrics():
    return Response(content=metrics.render(), media_type="text/plain; version=0.0.4")

@router.get("/api/v1/me")
def me(actor: Actor = Depends(get_actor)):
    return {"username": actor.username, "role": actor.role}

@router.post("/api/v1/releases", response_model=ReleaseView)
def create_release_endpoint(request: ReleaseCreate, db: Session = Depends(get_db), actor: Actor = Depends(require_roles("admin", "release-engineer"))):
    release = create_release(db, request)
    record_event(db, event_type="release.created", actor=actor.username, resource_type="release", resource_id=release.id, details=request.model_dump())
    metrics.inc("release_created")
    return release

@router.get("/api/v1/releases", response_model=list[ReleaseView])
def list_releases(db: Session = Depends(get_db), _: Actor = Depends(get_actor)):
    return db.query(Release).order_by(Release.id.desc()).all()

@router.get("/api/v1/releases/{release_id}", response_model=ReleaseView)
def get_release(release_id: int, db: Session = Depends(get_db), _: Actor = Depends(get_actor)):
    return get_release_or_404(db, release_id)

@router.post("/api/v1/releases/{release_id}/advance", response_model=ReleaseView)
def advance(release_id: int, db: Session = Depends(get_db), actor: Actor = Depends(require_roles("admin", "release-engineer"))):
    release = advance_release(db, get_release_or_404(db, release_id))
    record_event(db, event_type="release.advanced", actor=actor.username, resource_type="release", resource_id=release.id, details={"weight": release.current_weight})
    metrics.inc("release_advanced")
    return release

@router.post("/api/v1/releases/{release_id}/analyze", response_model=AnalysisView)
def analyze(release_id: int, request: AnalysisInput, db: Session = Depends(get_db), actor: Actor = Depends(require_roles("admin", "release-engineer"))):
    release = get_release_or_404(db, release_id)
    analysis = evaluate_release(db, release, request)
    record_event(db, event_type="release.analysis_completed", actor=actor.username, resource_type="release", resource_id=release.id, details={"analysis_id": analysis.id, "outcome": analysis.outcome, "recommendation": analysis.recommendation})
    metrics.inc("analysis_passed" if analysis.outcome == "PASSED" else "analysis_failed")
    if analysis.recommendation == "ROLLBACK":
        metrics.inc("automatic_rollback")
    return analysis

@router.get("/api/v1/releases/{release_id}/analyses", response_model=list[AnalysisView])
def analyses(release_id: int, db: Session = Depends(get_db), _: Actor = Depends(get_actor)):
    get_release_or_404(db, release_id)
    return db.query(AnalysisRun).filter(AnalysisRun.release_id == release_id).order_by(AnalysisRun.id.desc()).all()

@router.post("/api/v1/releases/{release_id}/promote", response_model=ReleaseView)
def promote(release_id: int, db: Session = Depends(get_db), actor: Actor = Depends(require_roles("admin", "release-engineer"))):
    release = promote_release(db, get_release_or_404(db, release_id))
    record_event(db, event_type="release.promoted", actor=actor.username, resource_type="release", resource_id=release.id)
    metrics.inc("release_promoted")
    return release

@router.post("/api/v1/releases/{release_id}/rollback", response_model=ReleaseView)
def rollback(release_id: int, db: Session = Depends(get_db), actor: Actor = Depends(require_roles("admin", "release-engineer"))):
    release = rollback_release(db, get_release_or_404(db, release_id))
    record_event(db, event_type="release.rolled_back", actor=actor.username, resource_type="release", resource_id=release.id)
    metrics.inc("manual_rollback")
    return release

@router.post("/api/v1/chaos/experiments", response_model=ChaosExperimentView)
def create_chaos(request: ChaosExperimentCreate, db: Session = Depends(get_db), actor: Actor = Depends(require_roles("admin", "release-engineer"))):
    if request.release_id is not None:
        get_release_or_404(db, request.release_id)
    experiment = create_experiment(db, request)
    record_event(db, event_type="chaos.scheduled", actor=actor.username, resource_type="chaos_experiment", resource_id=experiment.id, details=request.model_dump())
    metrics.inc("chaos_scheduled")
    return experiment

@router.get("/api/v1/chaos/experiments", response_model=list[ChaosExperimentView])
def list_chaos(db: Session = Depends(get_db), _: Actor = Depends(get_actor)):
    return db.query(ChaosExperiment).order_by(ChaosExperiment.id.desc()).all()

@router.post("/api/v1/chaos/experiments/{experiment_id}/start", response_model=ChaosExperimentView)
def start_chaos(experiment_id: int, db: Session = Depends(get_db), actor: Actor = Depends(require_roles("admin", "release-engineer"))):
    experiment = start_experiment(db, get_experiment_or_404(db, experiment_id))
    record_event(db, event_type="chaos.started", actor=actor.username, resource_type="chaos_experiment", resource_id=experiment.id)
    metrics.inc("chaos_started")
    return experiment

@router.post("/api/v1/chaos/experiments/{experiment_id}/complete", response_model=ChaosExperimentView)
def finish_chaos(experiment_id: int, request: ChaosComplete, db: Session = Depends(get_db), actor: Actor = Depends(require_roles("admin", "release-engineer"))):
    experiment = complete_experiment(db, get_experiment_or_404(db, experiment_id), request)
    record_event(db, event_type="chaos.completed", actor=actor.username, resource_type="chaos_experiment", resource_id=experiment.id, details=request.model_dump())
    metrics.inc("chaos_passed" if request.result == "PASSED" else "chaos_failed")
    return experiment

@router.get("/api/v1/audit-events")
def audit_events(db: Session = Depends(get_db), _: Actor = Depends(require_roles("admin", "release-engineer"))):
    return db.query(AuditEvent).order_by(AuditEvent.id.desc()).limit(200).all()

@router.get("/api/v1/dashboard/summary")
def dashboard(db: Session = Depends(get_db), _: Actor = Depends(get_actor)):
    statuses = dict(db.query(Release.status, func.count(Release.id)).group_by(Release.status).all())
    chaos_statuses = dict(db.query(ChaosExperiment.status, func.count(ChaosExperiment.id)).group_by(ChaosExperiment.status).all())
    return {"releases": db.query(Release).count(), "release_statuses": statuses, "analysis_runs": db.query(AnalysisRun).count(), "chaos_experiments": db.query(ChaosExperiment).count(), "chaos_statuses": chaos_statuses, "audit_events": db.query(AuditEvent).count()}
