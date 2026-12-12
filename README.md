# BookHub — onlayn kutubxona

Bepul va pullik kitoblarga ega onlayn kutubxona backend'i. Pullik kitoblarni sotib olish yoki ijaraga olish mumkin.
"Dasturlash texnologiyalari" fanining 15 ta topshirig'i shu bitta loyiha ustida bajariladi.

## Texnologiyalar

Python 3.12 · FastAPI · Pydantic · SQLAlchemy · Alembic · PostgreSQL · Redis · pytest · ruff · Docker · GitHub Actions

## Tuzilma

```
backend/   FastAPI ilovasi (src/bookhub), testlar, konfiguratsiya
docs/      reja, nazariy javoblar, diagrammalar, skrinshotlar
```

- Reja va arxitektura: [docs/roadmap.md](docs/roadmap.md)
- Nazariy javoblar: [docs/theory/](docs/theory/)

## Backend'ni ishga tushirish

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn bookhub.main:app --reload
```

- API hujjati: http://127.0.0.1:8000/docs
- Testlar: `pytest`
- Lint va format: `ruff check . && ruff format --check .`

## Topshiriqlar

| № | Mavzu | Nazariy qism |
|---|-------|--------------|
| 1 | Platformalar, IDE, Git | [01-platforms-and-git.md](docs/theory/01-platforms-and-git.md) |
| 2 | OOP: domen modeli, to'lov usullari | [02-oop.md](docs/theory/02-oop.md) |
| 3 | SOLID, toza kod, refaktoring | [03-solid-and-clean-code.md](docs/theory/03-solid-and-clean-code.md) |
| 4 | Singleton, Factory, Builder, Decorator | [04-creational-and-structural-patterns.md](docs/theory/04-creational-and-structural-patterns.md) |
| 5 | Observer, Strategy, Command | [05-behavioral-patterns.md](docs/theory/05-behavioral-patterns.md) |
| 6 | ORM, migratsiyalar, N+1 | [06-orm.md](docs/theory/06-orm.md) |
| 7 | Repository, tranzaksiyalar, Redis, xavfsizlik | [07-transactions-nosql-security.md](docs/theory/07-transactions-nosql-security.md) |
| 8–15 | Reja bo'yicha | [roadmap.md](docs/roadmap.md#15-qadam) |
