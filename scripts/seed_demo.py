from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from app.db import Base, SessionLocal, engine
from app.models import Release

Base.metadata.create_all(bind=engine)
db = SessionLocal()
try:
    if db.query(Release).count() == 0:
        db.add(Release(service_name="checkout-api", namespace="payments", version="2.4.0", previous_version="2.3.7", strategy="canary", status="IN_PROGRESS", current_weight=5, max_error_rate=0.02, max_p95_latency_ms=350, min_success_rate=0.98))
        db.commit()
        print("Seeded checkout-api canary release")
    else:
        print("Demo release already exists")
finally:
    db.close()
