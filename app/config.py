from __future__ import annotations
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./progressive_delivery.db")
    environment: str = os.getenv("APP_ENV", "local")
    service_name: str = os.getenv("SERVICE_NAME", "progressive-delivery-chaos-validation-platform")
    default_error_rate_threshold: float = float(os.getenv("DEFAULT_ERROR_RATE_THRESHOLD", "0.03"))
    default_p95_latency_threshold_ms: float = float(os.getenv("DEFAULT_P95_LATENCY_THRESHOLD_MS", "450"))
    default_success_rate_threshold: float = float(os.getenv("DEFAULT_SUCCESS_RATE_THRESHOLD", "0.97"))

settings = Settings()
