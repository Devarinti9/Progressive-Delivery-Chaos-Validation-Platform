from fastapi import FastAPI
from app.api.routes import router
from app.config import settings
from app.db import Base, engine
import app.models  # noqa: F401

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Progressive Delivery and Chaos Validation Platform", version="1.0.0", description="Release-engineering control plane for policy-gated progressive delivery and chaos validation.")
app.include_router(router)

@app.get("/")
def root():
    return {"service": settings.service_name, "docs": "/docs", "health": "/health"}
