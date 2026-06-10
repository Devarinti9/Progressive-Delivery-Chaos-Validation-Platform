from __future__ import annotations
from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base

def utcnow() -> datetime:
    return datetime.now(timezone.utc)

class Release(Base):
    __tablename__ = "releases"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service_name: Mapped[str] = mapped_column(String(120), index=True)
    namespace: Mapped[str] = mapped_column(String(120), default="default")
    version: Mapped[str] = mapped_column(String(80))
    previous_version: Mapped[str | None] = mapped_column(String(80), nullable=True)
    strategy: Mapped[str] = mapped_column(String(30), default="canary")
    status: Mapped[str] = mapped_column(String(40), default="CREATED", index=True)
    current_weight: Mapped[int] = mapped_column(Integer, default=0)
    target_weight: Mapped[int] = mapped_column(Integer, default=100)
    max_error_rate: Mapped[float] = mapped_column(Float, default=0.03)
    max_p95_latency_ms: Mapped[float] = mapped_column(Float, default=450.0)
    min_success_rate: Mapped[float] = mapped_column(Float, default=0.97)
    last_recommendation: Mapped[str | None] = mapped_column(String(40), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    analyses: Mapped[list["AnalysisRun"]] = relationship(back_populates="release", cascade="all, delete-orphan")

class AnalysisRun(Base):
    __tablename__ = "analysis_runs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    release_id: Mapped[int] = mapped_column(ForeignKey("releases.id"), index=True)
    success_rate: Mapped[float] = mapped_column(Float)
    error_rate: Mapped[float] = mapped_column(Float)
    p95_latency_ms: Mapped[float] = mapped_column(Float)
    saturation: Mapped[float] = mapped_column(Float, default=0.0)
    outcome: Mapped[str] = mapped_column(String(30))
    recommendation: Mapped[str] = mapped_column(String(40))
    details: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    release: Mapped[Release] = relationship(back_populates="analyses")

class ChaosExperiment(Base):
    __tablename__ = "chaos_experiments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    release_id: Mapped[int | None] = mapped_column(ForeignKey("releases.id"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(140))
    experiment_type: Mapped[str] = mapped_column(String(60))
    target: Mapped[str] = mapped_column(String(180))
    duration_seconds: Mapped[int] = mapped_column(Integer, default=30)
    status: Mapped[str] = mapped_column(String(30), default="SCHEDULED")
    result: Mapped[str | None] = mapped_column(String(30), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

class AuditEvent(Base):
    __tablename__ = "audit_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_type: Mapped[str] = mapped_column(String(80), index=True)
    actor: Mapped[str] = mapped_column(String(120))
    resource_type: Mapped[str] = mapped_column(String(80))
    resource_id: Mapped[str] = mapped_column(String(80))
    details: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
