# Dasturlash texnologiyalari — uy vazifalari

"Dasturlash texnologiyalari" fani bo'yicha 15 ta topshiriq (M1+A1 … M15+A15).
Platforma: **Python 3.12**, keyingi bosqichlarda **FastAPI**.

| № | Mavzu | Joylashuv | Holat |
|---|-------|-----------|-------|
| 01 | IDE, Git/GitHub, loyiha strukturasi | `src/dt_labs/lab01`, `docs/lab01.md` | ✅ |
| 02 | OOP: abstraksiya, polimorfizm, interfeyslar | `src/dt_labs/lab02` | ⏳ |
| 03 | SOLID va refaktoring | `src/dt_labs/lab03` | ⏳ |
| 04 | Singleton, Factory, Builder, Decorator | `src/dt_labs/lab04` | ⏳ |
| 05 | Observer, Strategy, Command | `src/dt_labs/lab05` | ⏳ |
| 06–10 | ORM, Repository, REST API, JWT, fayllar | `shop-api/` | ⏳ |
| 11 | Multithreading, race condition, deadlock | `src/dt_labs/lab11` | ⏳ |
| 12–15 | Async, testlar, Docker, CI/CD, yakuniy loyiha | `shop-api/` | ⏳ |

## Ishga tushirish

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Struktura

```
src/dt_labs/labNN/   — 1–5 va 11-topshiriqlar kodi
tests/               — testlar (test_labNN_*.py)
docs/labNN.md        — nazariy javoblar va hisobot
docs/screenshots/    — skrinshotlar
shop-api/            — 6–15-topshiriqlar uchun FastAPI loyihasi (keyinroq)
```

## Git qoidalari

- `main` — topshirilgan barqaror holat, `develop` — ishchi branch
- Har bir vazifa `feature/labNN-...` branch'ida bajariladi va `develop`ga Pull Request orqali qo'shiladi
- Commit xabarlari [Conventional Commits](https://www.conventionalcommits.org/) formatida:
  `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`
