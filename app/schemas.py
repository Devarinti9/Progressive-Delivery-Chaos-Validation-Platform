from __future__ import annotations
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

Strategy = Literal["canary", "blue-green"]
ExperimentType = Literal["pod-delete", "latency-injection", "dependency-failure", "cpu-stress"]

class ReleaseCreate(BaseModel):
    service_name: str = Field(min_length=2, max_length=120)
    namespace: str = Field(default="default", min_length=1, max_length=120)
    version: str = Field(min_length=1, max_length=80)
    previous_version: str | None = Field(default=None, max_length=80)
    strategy: Strategy = "canary"
    max_error_rate: float = Field(default=0.03, ge=0, le=1)
    max_p95_latency_ms: float = Field(default=450, ge=1)
    min_success_rate: float = Field(default=0.97, ge=0, le=1)

class AnalysisInput(BaseModel):
    success_rate: float = Field(ge=0, le=1)
    error_rate: float = Field(ge=0, le=1)
    p95_latency_ms: float = Field(ge=0)
    saturation: float = Field(default=0, ge=0, le=1)

class ChaosExperimentCreate(BaseModel):
    release_id: int | None = None
    name: str = Field(min_length=3, max_length=140)
    experiment_type: ExperimentType
    target: str = Field(min_length=2, max_length=180)
    duration_seconds: int = Field(default=30, ge=5, le=600)

class ChaosComplete(BaseModel):
    result: Literal["PASSED", "FAILED"]
    notes: str | None = Field(default=None, max_length=1000)

class ReleaseView(BaseModel):
    id: int
    service_name: str
    namespace: str
    version: str
    previous_version: str | None
    strategy: str
    status: str
    current_weight: int
    target_weight: int
    max_error_rate: float
    max_p95_latency_ms: float
    min_success_rate: float
    last_recommendation: str | None
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class AnalysisView(BaseModel):
    id: int
    release_id: int
    success_rate: float
    error_rate: float
    p95_latency_ms: float
    saturation: float
    outcome: str
    recommendation: str
    created_at: datetime
    model_config = {"from_attributes": True}

class ChaosExperimentView(BaseModel):
    id: int
    release_id: int | None
    name: str
    experiment_type: str
    target: str
    duration_seconds: int
    status: str
    result: str | None
    notes: str | None
    created_at: datetime
    completed_at: datetime | None
    model_config = {"from_attributes": True}
