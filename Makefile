# Gyakori parancsok. A backend parancsai az api/ mappában futnak (uv).
.PHONY: mobil mobil-telepites test-mobil visszaallitas-proba megfigyeles e2e kodlefedettseg mutacio gyors munkas mcp db api-telepites api migracio mintaadatok test-api lint-api lefedettseg web-telepites web test-web lint-web ellenorzes

db:            ## helyi PostgreSQL és levélfogó (Docker Compose); a fejlesztői konténerben ezek már futnak
	@if [ -n "$$RN_FEJLESZTOI_KONTENER" ]; then \
		echo "A fejlesztői konténerben az adatbázis és a levélfogó a konténerrel együtt indul (localhost:5432, localhost:8025)."; \
	else \
		docker compose up -d db mail; \
	fi

munkas:        ## háttérfolyamat: értesítések, emlékeztetők (ADR-0005)
	cd api && uv run --env-file ../.env python -m app.munkas

mcp:           ## a csak olvasó MCP-szerver kézi indítása (Claude Code a .mcp.json-ból indítja)
	cd api && uv run python -m app.mcp_szerver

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
	cd api && uv run ruff check . && uv run ruff format --check . && uv run mypy app

kodlefedettseg: ## ág-lefedettség a teljes backend-tesztkészlettel (küszöb: pyproject.toml)
	cd api && uv run pytest --cov

mutacio:       ## mutációs tesztelés a szabálysűrű modulokra (mutmut; eredmény: uv run mutmut results)
	cd api && rm -rf mutants && uv run mutmut run

gyors:         ## adatbázis nélküli tesztek, lint és típusellenőrzés – ezt futtatja a Stop-hook is
	cd api && uv run ruff check . && uv run mypy app && uv run pytest -q -m db_nelkul

e2e:           ## végponttól végpontig (Playwright): API + felület + rendezveny_e2e adatbázis
	cd web && pnpm e2e

visszaallitas-proba: ## mentés, visszaállítás ideiglenes adatbázisba, összevetés (REQ-305, docs/uzemeltetes.md)
	cd api && uv run --env-file ../.env python scripts/visszaallitas_proba.py

megfigyeles:   ## a teljes rendszer konténerben, Prometheusszal és a riasztási szabályokkal (http://localhost:9090)
	docker compose --profile teljes --profile megfigyeles up -d --build

lefedettseg:   ## követelmény–teszt táblázat (a PR leírásába)
	cd api && uv run python scripts/lefedettseg.py --markdown

web-telepites: ## a felület függőségei
	cd web && pnpm install --frozen-lockfile

web:           ## fejlesztői felület: http://localhost:5173 (az API-t a make api indítja)
	cd web && pnpm dev

test-web:      ## felületi tesztek (Vitest, MSW, axe-core)
	cd web && pnpm test

lint-web:      ## típusellenőrzés és oxlint
	cd web && pnpm tipusok && pnpm lint

mobil-telepites: ## a mobilalkalmazás függőségei (npm, zárolt változatokkal)
	cd mobile && npm ci

mobil:         ## Expo fejlesztői szerver; a telefonról: EXPO_PUBLIC_API_CIM=http://<gép-IP>:8000
	cd mobile && npx expo start

test-mobil:    ## a mobilalkalmazás tesztjei és típusellenőrzése
	cd mobile && npm run tipusok && npm test

ellenorzes: lint-api kodlefedettseg lint-web test-web ## a PR előtt (az e2e és a mutacio külön, lassabb)
