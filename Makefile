# Gyakori parancsok. A backend parancsai az api/ mappában futnak (uv).
.PHONY: db api-telepites api migracio mintaadatok test-api lint-api lefedettseg ellenorzes

db:            ## helyi PostgreSQL (Docker Compose)
	docker compose up -d db

api-telepites: ## függőségek a zárolt változatokkal
	cd api && uv sync

migracio:      ## séma a legfrissebb migrációra
	cd api && uv run --env-file ../.env alembic upgrade head

mintaadatok:   ## tesztfelhasználók és rendezvények egy üres fejlesztői adatbázisba
	cd api && uv run --env-file ../.env python -m app.mintaadatok

api:           ## fejlesztői szerver: http://localhost:8000/docs
	cd api && uv run --env-file ../.env uvicorn app.main:app --reload

test-api:      ## tesztek a rendezveny_teszt adatbázison
	cd api && uv run pytest

lint-api:      ## stílus és statikus ellenőrzés
	cd api && uv run ruff check . && uv run ruff format --check .

lefedettseg:   ## követelmény–teszt táblázat (a PR leírásába)
	cd api && uv run python scripts/lefedettseg.py --markdown

ellenorzes: lint-api test-api ## a PR előtt
