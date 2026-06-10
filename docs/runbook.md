# Operational Runbook

## API will not start

1. Confirm Python dependencies: `python -m pip install -r requirements-dev.txt`.
2. Confirm the environment file exists: `cp .env.example .env`.
3. Remove a stale SQLite database only if local demo data can be discarded: `rm -f progressive_delivery.db`.
4. Start with: `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000`.

## Release analysis failed

1. Review the latest analysis record.
2. Identify which threshold failed.
3. Confirm automatic rollback reset traffic weight to zero.
4. Review application logs and dashboards.
5. Create a follow-up change before attempting a new release.

## Chaos experiment failed

1. Stop additional experiments.
2. Confirm workload recovery.
3. Review target selector and duration.
4. Record the failure as a resilience defect.
5. Do not promote the associated release until the issue is addressed.

## Docker mode

```bash
docker compose up --build -d
docker compose ps
docker compose logs api --tail=100
```
