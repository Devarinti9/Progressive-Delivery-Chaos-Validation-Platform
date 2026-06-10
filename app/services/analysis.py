from __future__ import annotations
import json
from sqlalchemy.orm import Session
from app.models import AnalysisRun, Release
from app.schemas import AnalysisInput

def evaluate_release(db: Session, release: Release, sample: AnalysisInput) -> AnalysisRun:
    reasons: list[str] = []
    if sample.error_rate > release.max_error_rate:
        reasons.append(f"error_rate {sample.error_rate:.4f} exceeds {release.max_error_rate:.4f}")
    if sample.p95_latency_ms > release.max_p95_latency_ms:
        reasons.append(f"p95_latency_ms {sample.p95_latency_ms:.2f} exceeds {release.max_p95_latency_ms:.2f}")
    if sample.success_rate < release.min_success_rate:
        reasons.append(f"success_rate {sample.success_rate:.4f} is below {release.min_success_rate:.4f}")
    if sample.saturation >= 0.90:
        reasons.append(f"saturation {sample.saturation:.4f} is at or above 0.9000")
    if reasons:
        outcome, recommendation = "FAILED", "ROLLBACK"
    elif release.current_weight >= 100:
        outcome, recommendation = "PASSED", "PROMOTE"
    else:
        outcome, recommendation = "PASSED", "ADVANCE"
    analysis = AnalysisRun(release_id=release.id, success_rate=sample.success_rate, error_rate=sample.error_rate, p95_latency_ms=sample.p95_latency_ms, saturation=sample.saturation, outcome=outcome, recommendation=recommendation, details=json.dumps({"reasons": reasons}, sort_keys=True))
    db.add(analysis)
    release.last_recommendation = recommendation
    if recommendation == "ROLLBACK":
        release.status = "ROLLED_BACK"
        release.current_weight = 0
    else:
        release.status = "ANALYZED"
    db.commit()
    db.refresh(analysis)
    db.refresh(release)
    return analysis
