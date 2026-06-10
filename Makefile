.PHONY: install run test seed compose-up compose-down
install:
	python -m pip install -r requirements-dev.txt
run:
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
seed:
	python scripts/seed_demo.py
test:
	python -m pytest -q
compose-up:
	docker compose up --build -d
compose-down:
	docker compose down --remove-orphans
