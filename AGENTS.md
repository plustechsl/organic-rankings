# Organic Rankings — guía para agentes

Monorepo: `api/` (FastAPI + PostgreSQL + Redis), `web/` (Next.js), `scripts/` (operativa) y
`docker-compose*.yml` en la raíz.

## Reglas generales
- Todo corre en Docker. Producción: `docker compose up -d`.
  Desarrollo: `docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d`.
- Nunca versionar `.env`, backups ni `estructura.txt`.
- No hay Alembic: el esquema se crea con `create_all` y los cambios de columnas van en
  `api/app/db/migrations.py`.

## API (`api/app/`)
- `main.py`: arranque y registro de routers.
- `routers/`: endpoints HTTP (un fichero por recurso).
- `services/`: lógica de dominio sin HTTP (`translations`, `ai_detect`, `sensitivity_detect`).
- `integrations/`: acceso a servicios externos (`translator`, `turnstile`, `page_fetch`).
- `core/`: config, seguridad, dependencias, rate limit, utilidades.
- `db/`: engine/sesión y migraciones ligeras.
- `models/` y `schemas/`: SQLAlchemy y Pydantic.
- Imports siempre absolutos: `from app.<paquete>.<modulo> import ...`.

## Web (`web/`)
Reglas específicas de Next.js en `web/AGENTS.md` (bloque autogenerado por `next dev`; no editarlo).
