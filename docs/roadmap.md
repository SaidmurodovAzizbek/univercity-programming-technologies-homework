# BookHub — loyiha rejasi va tamoyillari

## Loyiha g'oyasi

**BookHub** — onlayn kutubxona backend'i (REST API).

- Katalogda kitoblar, mualliflar va janrlar bor. Ularni qidirish, filtrlash va saralash mumkin.
- Kitoblar **bepul** yoki **pullik** bo'ladi.
  - Bepul kitobni ro'yxatdan o'tgan har bir foydalanuvchi o'qiy oladi va yuklab oladi.
  - Pullik kitobga kirish faqat to'lovdan keyin ochiladi: **doimiy xarid** yoki **muddatli ijara** (7 yoki 30 kun).
- To'lov karta yoki hamyon orqali qilinadi, chegirmalar va promo-kodlar qo'llanadi. To'lov provayderlari simulyatsiya qilinadi, real pul ishlatilmaydi.
- Xariddan keyin foydalanuvchiga chek (email, SMS yoki push) yuboriladi. Muddati o'tgan ijaralar avtomatik yopiladi.
- Rollar: `ADMIN` katalogni boshqaradi, `USER` kitob o'qiydi va sotib oladi.

## Arxitektura tamoyillari

**Qatlamli (clean) arxitektura.** Bog'liqliklar faqat ichkariga yo'naladi:

```
api  ──▶  services  ──▶  domain  ◀──  infrastructure
```

| Qatlam | Vazifasi | Nimaga bog'liq emas |
|--------|----------|---------------------|
| `domain` | Entity'lar, qiymat obyektlari, biznes qoidalari, interfeyslar (`Protocol`), hodisalar | FastAPI, SQLAlchemy, Redis — hech qanday freymvork |
| `services` | Use case'lar: kitob sotib olish, ijaraga olish, katalogni boshqarish | HTTP va konkret ma'lumotlar bazasi |
| `infrastructure` | SQLAlchemy repozitoriylari, kesh, fayl saqlash, to'lov va bildirishnoma provayderlari | HTTP |
| `api` | FastAPI router'lar, Pydantic sxemalar (DTO), `Depends` orqali DI | Ma'lumotlar bazasi tafsilotlari |
| `core` | Konfiguratsiya, xavfsizlik, log, umumiy xatolar | — |

Bu tuzilishdan uchta afzallik kelib chiqadi:

- **Domen sof qoladi.** Biznes qoidalari freymvorksiz unit testlanadi.
- **Infratuzilma almashtiriladi.** Xotiradagi repozitoriyni SQLAlchemy'ga almashtirish servis kodini o'zgartirmaydi (DIP).
- **Har bir qatlamni alohida testlash mumkin.**

## Kod qoidalari

- PEP 8 va `ruff` (lint + format). Qator uzunligi 100.
- Hamma joyda type hints.
- Izoh o'rniga aniq nomlar: kod o'zini o'zi tushuntiradi.
- Kichik funksiyalar va bitta mas'uliyat (SRP). Interfeyslar `typing.Protocol` yoki `abc.ABC` orqali.
- Konfiguratsiya faqat environment o'zgaruvchilaridan olinadi (`.env`). Maxfiy ma'lumot kodda bo'lmaydi.
- Har bir yangi funksionallik test bilan keladi.

## Git qoidalari

- `main`: barqaror holat. `develop`: ishchi branch.
- Har bir vazifa `develop`dan ochilgan `feature/<nom>` branch'ida bajariladi.
- Commit xabarlari Conventional Commits formatida: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`.
- Pull Request ochish va merge qilishni loyiha egasi bajaradi.

## Papkalar tuzilishi (maqsad)

```
.
├── backend/
│   ├── src/bookhub/
│   │   ├── api/              routes, schemas, dependencies
│   │   ├── core/             config, security, logging, exceptions
│   │   ├── domain/           entities, value objects, events, interfaces
│   │   ├── services/         use cases
│   │   ├── infrastructure/   db, repositories, cache, storage, payments, notifications
│   │   └── main.py
│   ├── tests/                unit/, integration/
│   ├── migrations/           Alembic
│   ├── scripts/              CLI vositalar va demolar
│   ├── pyproject.toml
│   └── Dockerfile
├── docs/
│   ├── roadmap.md            shu hujjat
│   ├── theory/               nazariy javoblar (01–15)
│   ├── diagrams/             UML, ER, sequence, arxitektura
│   └── screenshots/
├── docker-compose.yml
└── .github/workflows/
```

## 15 qadam

Har bir qadam bitta topshiriqqa mos keladi. Kod umumiy loyihaga qo'shiladi, nazariy javoblar esa `docs/theory/NN-*.md` fayllariga yoziladi.

| № | Topshiriq mavzusi | BookHub'da nima qilinadi |
|---|-------------------|--------------------------|
| 1 | Platformalar, IDE, Git | Repozitoriy, `backend/` skeleti (FastAPI, src-layout, config, `/health`), ruff + pytest, branch'lar |
| 2 | OOP | Domen modeli: `Book`, `Author`, `Genre`, `User`, `Purchase`. To'lov moduli: `PaymentMethod` → `CardPayment`, `WalletPayment`, `GiftCardPayment` (polimorfizm). Kitob formatlari: abstrakt `BookEdition` → `PdfEdition`, `EpubEdition`, `AudioEdition`. Modullar (`domain`, `services`, `interfaces`) interfeyslar orqali bog'lanadi. Transport domeni UML diagrammasi |
| 3 | SOLID, refaktoring | Ataylab yozilgan `CheckoutManager` god-class (chegirma + to'lov + hisob-faktura + email) SRP bo'yicha bo'linadi. `if/else` chegirmalar → `DiscountPolicy` strategiyalari (OCP). Servislar repozitoriy va notifier abstraksiyalariga bog'lanadi (DIP, ISP). Before/after hisobot |
| 4 | Yaratuvchi va strukturaviy pattern'lar | `ConfigManager` singleton (thread-safe). `NotificationFactory` (email, SMS, push). `SalesReport` uchun fluent Builder. Notifier'ga Decorator: logging va shifrlash |
| 5 | Xulq-atvor pattern'lari | `EventBus` (Observer): `BookPurchased` hodisasiga chek, statistika va audit obunachilari. Kirish narxi strategiyalari: xarid, 7 kunlik va 30 kunlik ijara, runtime'da almashtiriladi. O'quvchi qaydlari uchun Command orqali Undo/Redo |
| 6 | ORM | SQLAlchemy 2.0 + Alembic, PostgreSQL (testlarda SQLite), `.env`. Entity'lar va bog'lanishlar: kitob–muallif M2M, buyurtma–element 1:N. 3 ta migratsiya, seed ma'lumotlar. N+1 muammosi va uning yechimi (`selectinload`) |
| 7 | Tranzaksiyalar, NoSQL, xavfsizlik | Generik `Repository` + Unit of Work. Checkout tranzaksiyasi rollback testi bilan. Redis kesh. SQL injection'ga zaif qidiruvni tuzatish. Parollar argon2 bilan hash qilinadi |
| 8 | REST API | Kitoblar CRUD, pagination, filtr (janr, muallif, narx, bepul/pullik), saralash, DTO va validatsiya (400/422). Postman collection, Swagger |
| 9 | Autentifikatsiya | `/auth/register`, `/auth/login`. JWT access va refresh token. RBAC: `ADMIN` va `USER`. Pullik kitobga kirishni tekshirish |
| 10 | Mikroxizmatlar, fayllar, xatolar | Kitob muqovasi (jpg, png) va fayli (pdf) yuklanadi, hajmi cheklanadi. Thumbnail yaratiladi, metadata bazada saqlanadi. Yuklab olishda kirish huquqi tekshiriladi. Global exception handler, yagona JSON xato formati. Mikroxizmatlarga ajratish diagrammasi |
| 11 | Multithreading | Katalogni ommaviy import qilish: `ThreadPoolExecutor` bilan 100 ta muqovani parallel qayta ishlash va ketma-ket variant bilan solishtirish. Producer–Consumer pipeline. Yuklab olishlar hisoblagichida race condition va lock bilan yechim. Deadlock demo va thread dump |
| 12 | Async, event-driven | `httpx` bilan tashqi API'dan kitob metadata'sini parallel olish. `BackgroundTasks` orqali chek yuborish. Scheduler: ijaralarni yopish va eski fayllarni tozalash. Redis navbati orqali event producer va consumer |
| 13 | Testlash, TDD | `PurchaseService` uchun 10+ unit test. Mock repozitoriylar. SQLite bilan integration testlar. Promo-kod funksiyasi TDD bilan yoziladi. `pytest-cov` qamrovi ≥ 70% |
| 14 | Docker | Multi-stage `Dockerfile` (non-root), `.dockerignore`. `docker-compose.yml`: api, postgres, redis, pgadmin, volume'lar va healthcheck |
| 15 | CI/CD, deploy, monitoring | GitHub Actions: lint → test → docker build. Prometheus metrikalar, `/health`, deploy yo'riqnomasi. Arxitektura va ER diagrammalar, taqdimot |
