from __future__ import annotations
from datetime import datetime, timezone
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models import ChaosExperiment
from app.schemas import ChaosComplete, ChaosExperimentCreate

def create_experiment(db: Session, request: ChaosExperimentCreate) -> ChaosExperiment:
    experiment = ChaosExperiment(**request.model_dump(), status="SCHEDULED")
    db.add(experiment)
    db.commit()
    db.refresh(experiment)
    return experiment

def start_experiment(db: Session, experiment: ChaosExperiment) -> ChaosExperiment:
    if experiment.status != "SCHEDULED":
        raise HTTPException(status_code=409, detail="Only scheduled experiments can be started")
    experiment.status = "RUNNING"
    db.commit()
    db.refresh(experiment)
    return experiment

def complete_experiment(db: Session, experiment: ChaosExperiment, request: ChaosComplete) -> ChaosExperiment:
    if experiment.status not in {"SCHEDULED", "RUNNING"}:
        raise HTTPException(status_code=409, detail="Experiment is already completed")
    experiment.status = "COMPLETED"
    experiment.result = request.result
    experiment.notes = request.notes
    experiment.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(experiment)
    return experiment
