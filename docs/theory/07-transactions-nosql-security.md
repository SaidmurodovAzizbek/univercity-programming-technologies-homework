# Topshiriq №7: M7 + A7

**M7 (Nazariy):** Relyatsion va NoSQL ma'lumotlar bazalari integratsiyasi. Tranzaksiyalar, ACID tamoyillari va xavfsizlik.
**A7 (Amaliy):** CRUD amallarini to'liq bajaruvchi ma'lumotlar bazasi qatlamini (Repository pattern) yaratish.

Talaba F.I.Sh.: Saidmurodov Azizbek Guruh: DIM-24

---

## A. Nazariy qism

### 1. ACID: bank o'tkazmasi misolida

Misol: Ali o'z hisobidan Valining hisobiga 100 000 so'm o'tkazadi.
```sql
BEGIN;
UPDATE accounts SET balance = balance - 100000 WHERE owner = 'Ali';
UPDATE accounts SET balance = balance + 100000 WHERE owner = 'Vali';
INSERT INTO transfers (from_owner, to_owner, amount) VALUES ('Ali', 'Vali', 100000);
COMMIT;
```

| Xossa | Ma'nosi | Bank misolida |
|-------|---------|---------------|
| **A**tomicity (bo'linmaslik) | Tranzaksiya to'liq bajariladi yoki umuman bajarilmaydi | Ali hisobidan pul yechilib, Vali hisobiga yozishda server o'chib qolsa, `ROLLBACK` bo'ladi: pul "havoda" yo'qolmaydi |
| **C**onsistency (izchillik) | Tranzaksiya bazani bir to'g'ri holatdan boshqa to'g'ri holatga o'tkazadi; cheklovlar buzilmaydi | `CHECK (balance >= 0)` tufayli Alida 50 000 bo'lsa, o'tkazma rad etiladi. Ikki hisobning umumiy summasi o'zgarmaydi |
| **I**solation (izolyatsiya) | Parallel tranzaksiyalar bir-birining oraliq holatini ko'rmaydi | Hisobot tranzaksiyasi Ali hisobidan yechilgan, lekin Valiga hali yozilmagan holatni ko'rmaydi |
| **D**urability (barqarorlik) | `COMMIT` dan keyin ma'lumot elektr o'chsa ham saqlanadi | Mijoz "O'tkazma bajarildi" xabarini olgach, pul qaytib "yo'qolmaydi": WAL jurnali diskka yozilgan |

BookHub'da xuddi shu holat buyurtmada yuz beradi: hamyondan pul yechish, buyurtma va elementlarini yozish. `OrderService` bularning hammasini bitta Unit of Work tranzaksiyasida bajaradi.

### 2. Izolyatsiya darajalari va anomaliyalar

**Anomaliyalar:**
- **Dirty read** — boshqa tranzaksiyaning hali commit qilinmagan (keyin rollback bo'lishi mumkin) o'zgarishini o'qish.
- **Non-repeatable read** — bitta tranzaksiyada bir qatorni ikki marta o'qiganda turli qiymat olish: orada boshqa tranzaksiya uni o'zgartirib commit qilgan.
- **Phantom read** — bir xil shartli so'rov ikkinchi marta bajarilganda yangi qatorlar paydo bo'lishi yoki yo'qolishi: boshqa tranzaksiya `INSERT`/`DELETE` qilgan.
- **Lost update / write skew** — ikki tranzaksiya bir xil ma'lumotni o'qib, bir-birining yozuvini "bosib" ketishi.

| Daraja | Dirty read | Non-repeatable read | Phantom read | Izoh |
|--------|:---------:|:-------------------:|:------------:|------|
| Read Uncommitted | Mumkin | Mumkin | Mumkin | PostgreSQL'da amalda Read Committed kabi ishlaydi |
| **Read Committed** | ✗ | Mumkin | Mumkin | PostgreSQL va Oracle'da standart daraja |
| **Repeatable Read** | ✗ | ✗ | Mumkin (standartda) | MySQL InnoDB'da standart. PostgreSQL snapshot tufayli phantom'ni ham oldini oladi |
| **Serializable** | ✗ | ✗ | ✗ | Natija ketma-ket bajarilgandek bo'ladi. Ziddiyatda tranzaksiya rad etiladi va qayta urinish kerak |

Daraja oshgan sari izchillik ortadi, lekin parallellik kamayadi: blokirovkalar ko'payadi va qayta urinishlar kerak bo'ladi. Pul bilan ishlashda odatda Read Committed bilan birga `SELECT ... FOR UPDATE` (qatorni bloklash) yoki optimistik versiyalash ishlatiladi.

### 3. Relyatsion va NoSQL; CAP teoremasi

| | Relyatsion (PostgreSQL, MySQL) | Document (MongoDB) | Key-value (Redis) | Graph (Neo4j) |
|--|-------------------------------|--------------------|-------------------|---------------|
| Model | Jadvallar, qatorlar, FK | JSON/BSON hujjatlar | Kalit → qiymat | Tugunlar va qirralar |
| Sxema | Qat'iy, oldindan beriladi | Moslashuvchan | Yo'q | Moslashuvchan |
| So'rov tili | SQL, JOIN | Hujjat filtrlari, aggregation pipeline | `GET`/`SET`, ma'lumot tuzilmalari | Cypher (yo'l bo'yicha qidiruv) |
| Tranzaksiya | To'liq ACID | Hujjat darajasida (4.0 dan beri ko'p hujjatli ham) | Atomar buyruqlar, `MULTI` | ACID (Neo4j) |
| Masshtablash | Asosan vertikal, replikalar | Gorizontal (sharding) | Gorizontal, xotirada juda tez | Murakkabroq |
| Kuchli tomoni | Murakkab bog'lanishlar, yaxlitlik, hisobotlar | O'zgaruvchan tuzilmali obyektlar, kontent | Kesh, sessiya, navbat, hisoblagichlar | Ijtimoiy tarmoq, tavsiyalar, firibgarlikni aniqlash |

**CAP teoremasi** (Eric Brewer). Taqsimlangan tizim tarmoq bo'linishi (**P**artition) yuz berganda quyidagilardan faqat bittasini kafolatlay oladi:
- **C**onsistency — har bir o'qish eng oxirgi yozuvni ko'radi;
- **A**vailability — har bir so'rov xatosiz javob oladi.

Tarmoqdagi taqsimlangan tizimda bo'linish muqarrar, shuning uchun amalda tanlov **CP** yoki **AP** o'rtasida bo'ladi:
- **CP** (HBase, etcd, MongoDB majority write concern bilan): bo'linishda bir qism so'rovlar rad etiladi, lekin ma'lumot doim to'g'ri.
- **AP** (Cassandra, DynamoDB, CouchDB): har doim javob beradi, lekin vaqtincha eskirgan ma'lumot qaytishi mumkin (eventual consistency).

Bitta serverdagi PostgreSQL bo'linmaydi, shuning uchun u CAP'ning emas, ACID'ning sohasi. PACELC teoremasi buni to'ldiradi: bo'linish bo'lmaganda ham kechikish (latency) va izchillik orasida tanlov bor.

### 4. SQL Injection va uning oldini olish

**SQL injection** — foydalanuvchi kiritgan matn SQL so'rov matniga to'g'ridan-to'g'ri qo'shilganda, hujumchi so'rov tuzilishini o'zgartira olishi.

```python
sql = f"SELECT * FROM books WHERE title LIKE '%{query}%'"
```
`query = "zzz' OR '1'='1' --"` bo'lsa, shart doim rost bo'ladi va hamma qatorlar qaytadi. `UNION SELECT ... FROM users` bilan esa boshqa jadvallar (email, parol hash) o'g'irlanadi. Ba'zi drayverlarda `; DROP TABLE` ham bajariladi.

**Himoya choralari:**
1. **Parametrli so'rovlar** (prepared statements). So'rov matni va qiymatlar bazaga alohida yuboriladi, qiymat hech qachon SQL kod sifatida talqin qilinmaydi:
   ```python
   session.execute(text("SELECT * FROM books WHERE title LIKE :pattern"), {"pattern": f"%{query}%"})
   ```
2. **ORM / query builder.** `select(BookRecord).where(BookRecord.title.ilike(pattern))` har doim parametrli SQL yaratadi. Lekin ORM ichida ham `text(f"...")` yoki `.filter(f"...")` qilinsa, himoya yo'qoladi.
3. **Least privilege** (minimal huquqlar). Ilova bazaga `superuser` sifatida emas, faqat kerakli `SELECT/INSERT/UPDATE` huquqli rol bilan ulanadi: `DROP`, `ALTER`, boshqa sxemalarga kirish yo'q. Hujum muvaffaqiyatli bo'lsa ham zarar cheklanadi.
4. **Kiritishni tekshirish.** Pydantic orqali uzunlik, tur va oq ro'yxat tekshiriladi. Ustun yoki tartiblash nomlari parametrlana olmaydi, ular faqat oq ro'yxatdan tanlanadi.
5. **LIKE wildcard'larini ekranlash.** `%` va `_` maxsus belgilar, ular ham ekranlanadi.
6. **Qo'shimcha qatlamlar.** Xatolarni foydalanuvchiga ko'rsatmaslik, WAF, statik tahlil (ruff `S608`, bandit, semgrep), so'rovlar logini kuzatish.

### 5. Mini-tadqiqot: BookHub uchun polyglot persistence

**Polyglot persistence** — har bir ma'lumot turini unga eng mos baza turida saqlash.

| Ma'lumot | Qayerda | Asoslash |
|----------|---------|----------|
| Foydalanuvchilar, hamyon balansi, buyurtmalar, to'lovlar | **PostgreSQL** | Pul bilan bog'liq: ACID, FK, `CHECK` cheklovlari, aniq hisobotlar shart. Bitta buyurtma bir nechta jadvalni atomar o'zgartiradi |
| Katalog: kitob, muallif, janr, nashr formati | **PostgreSQL** | Bog'lanishlar ko'p (M:N), qidiruv uchun indekslar va `pg_trgm`/full-text search yetarli |
| Katalog sahifasi keshi, mashhur kitoblar | **Redis** (TTL bilan) | Tez-tez o'qiladi, kam o'zgaradi. Xotirada mikrosekundlarda javob beradi, yo'qolsa PostgreSQL'dan qayta tiklanadi |
| Sessiyalar, refresh token'lar, rate limiting hisoblagichlari | **Redis** | Qisqa muddatli, `EXPIRE` bilan avtomatik o'chadi, `INCR` atomar |
| O'quvchi qaydlari, belgilar (highlight), o'qish progressi | **MongoDB** | Har bir kitob va o'quvchi uchun tuzilmasi o'zgaruvchan hujjat, ko'p yozuv, JOIN kerak emas |
| Audit log, hodisalar tarixi | **MongoDB** (yoki ClickHouse) | Faqat qo'shiladi (append-only), hajmi katta, sxemasi hodisa turiga qarab farq qiladi |
| "Bu kitobni o'qiganlar yana nimani o'qidi" tavsiyalari | **Neo4j** (kelajakda) | O'quvchi–kitob–muallif grafi bo'yicha yo'l so'rovlari |

**Narxi:**
- bir nechta bazani boshqarish, zaxira nusxa olish va monitoring qilish kerak;
- bazalar orasida izchillik kafolatlanmaydi.

Shuning uchun BookHub'da:
- **haqiqat manbai doim PostgreSQL**;
- Redis faqat kesh: yo'qolsa ham zarar yo'q, `CachedCatalog` yozishda keshni bekor qiladi;
- hodisalar commit'dan keyin tarqatiladi (`BufferedEventPublisher`), shunda MongoDB yoki boshqa tizimga bekor qilingan buyurtma haqida xabar ketmaydi.

---

## B. Amaliy qism

Barcha o'zgarishlar `feature/transactions-security` branch'ida:

```
465242f feat(persistence): add generic crud repository with sqlalchemy implementation
8c2aa68 feat(events): add buffered publisher for events released after commit
340038b feat(orders): place orders atomically through a sqlalchemy unit of work
2a14bae feat(cache): add redis-backed catalog cache with in-memory fallback
815b09d feat(catalog): add book title search
153acba fix(security): parameterize book title search to prevent sql injection
2ca9e26 feat(security): hash passwords with argon2 and add authentication
```

### Vazifa 1 (Asosiy): Generik Repository

Interfeys (`domain/shared/repository.py`):
```python
class Repository[EntityT: Entity](Protocol):
    def create(self, entity: EntityT) -> EntityT: ...
    def get_by_id(self, entity_id: UUID) -> EntityT | None: ...
    def get_all(self) -> list[EntityT]: ...
    def update(self, entity: EntityT) -> EntityT: ...
    def delete(self, entity_id: UUID) -> None: ...
```

ORM implementatsiyasi (`infrastructure/persistence/generic.py`):
- `SqlAlchemyRepository[EntityT, RecordT]` CRUD'ni bir marta amalga oshiradi;
- domen ↔ yozuv o'girish `RecordMapper` protokoliga topshirilgan;
- yo'q obyektni yangilash yoki o'chirish `EntityNotFoundError` beradi.

Konkret repozitoriylar faqat mapper beradi:
```python
class SqlAlchemyAuthorRepository(SqlAlchemyRepository[Author, AuthorRecord]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, AuthorRecord, AuthorMapper())
```
`SqlAlchemyUserRepository` ham shu bazadan meros oladi va `get_by_email` qo'shadi.

### Vazifa 2 (O'rta): Tranzaksiya va rollback

- `SqlAlchemyUnitOfWork` bitta sessiyada uchta repozitoriyni beradi. `with` blokidan `commit()` siz yoki xato bilan chiqilsa, `rollback()` bajariladi.
- `OrderService.place_order()` bitta tranzaksiyada quyidagilarni bajaradi:
  1. hamyondan pul yechadi;
  2. `orders` va `order_items` qatorlarini yozadi;
  3. yangi balansni saqlaydi;
  4. `commit` qiladi.
- Hodisalar (`BookPurchased`, `CheckoutCompleted`) `BufferedEventPublisher` da ushlab turiladi va **faqat commit'dan keyin** tarqatiladi.

Rollback isboti (`tests/integration/persistence/test_order_transaction.py`):

| Test | Stsenariy | Kutilgan natija |
|------|-----------|-----------------|
| `test_successful_order_is_committed` | Oddiy buyurtma | 1 ta order, 2 ta element, balans 100 000 → 35 000, 3 ta hodisa |
| `test_failure_after_writes_rolls_back_everything` | Buyurtma qatorlari bazaga **flush qilingandan keyin** balansni saqlashda `ConnectionError` | 0 ta order, 0 ta element, balans 100 000 o'zgarmagan, hech qanday hodisa yo'q |
| `test_declined_payment_writes_nothing` | Hamyonda mablag' yetarli emas | Hech narsa yozilmaydi |
| `test_unit_of_work_without_commit_discards_changes` | `commit()` chaqirilmagan | O'zgarish saqlanmaydi |

### Vazifa 3 (Murakkab): Redis, SQL injection, argon2

**Redis kesh:**
- `services/cache.py` — `Cache` protokoli (`get`, `set` TTL bilan, `delete`).
- `RedisCache` — `bookhub:` namespace bilan ishlaydi. `InMemoryCache` — Redis yo'q muhit uchun.
- `build_cache(settings)` tanlaydi: `BOOKHUB_REDIS_URL` berilgan bo'lsa Redis, aks holda xotira.
- `CachedCatalog` katalog ro'yxatini JSON ko'rinishida 5 daqiqaga keshlaydi; yangi kitob qo'shilganda keshni bekor qiladi.
- Testlarda `fakeredis` ishlatilgan: ikkinchi o'qish bazaga murojaat qilmaydi (`list_calls == 1`), TTL o'rnatiladi.

**SQL injection — oldin/keyin:**

*Oldin* (`815b09d`):
```python
sql = f"SELECT * FROM books WHERE title LIKE '%{query}%' ORDER BY title"
statement = select(BookRecord).from_statement(text(sql))
```
Tekshiruv natijasi:
- `zzz' OR '1'='1' --` → **barcha 8 ta kitob** qaytdi;
- `zzz' UNION SELECT id, email, ... FROM users --` → `users` jadvali qatorlari kitob sifatida o'qildi (ma'lumot sizib chiqishi).

*Keyin* (`153acba`):
```python
pattern = f"%{escape_like(query.strip())}%"
select(BookRecord).where(BookRecord.title.ilike(pattern, escape="\\"))
```
- Qiymat bog'langan parametr (`:title_1`) sifatida yuboriladi.
- `%` va `_` ekranlanadi: `"%"` qidiruvi faqat nomida `%` bor kitobni topadi.
- `test_search_security.py` uchta hujum turini (tautology, union, stacked query) tekshiradi: natija bo'sh, `books` jadvali joyida.

**Parollar — argon2id:**
- `Argon2PasswordHasher`: `argon2-cffi`, `t=3`, `m=64 MiB`, `p=4`. Har bir hash'da tasodifiy salt bor.
- Bazada faqat `$argon2id$v=19$m=65536,t=3,p=4$...` ko'rinishidagi satr saqlanadi (`0004` migratsiyasi `users.password_hash` ustunini qo'shadi).
- `AccountService.register(email, full_name, password)`:
  - parol siyosati: kamida 8 belgi, harf va raqam bo'lishi shart;
  - parol hash qilinib saqlanadi.
- `AccountService.authenticate()`:
  - noto'g'ri parol va noma'lum email uchun **bir xil** xabar qaytaradi, shunda email mavjudligi oshkor bo'lmaydi;
  - hash parametrlari eskirgan bo'lsa, kirish paytida qayta hash qiladi (`needs_rehash`).

```bash
cd backend
alembic upgrade head      # 0001 → 0004
alembic check             # No new upgrade operations detected.
python scripts/seed_database.py
python scripts/demo_accounts.py
pytest -q                 # 187 passed
```

### Xavfsizlik bo'yicha qisqa hisobot

| Xavf | Holat | Chora |
|------|-------|-------|
| SQL injection (A03:2021) | Qidiruvda topildi va tuzatildi | Parametrli ORM so'rov, LIKE ekranlash, regressiya testlari |
| Parollarni ochiq saqlash (A02:2021) | Oldini olingan | argon2id, salt, avtomatik rehash |
| Foydalanuvchi mavjudligini aniqlash | Oldini olingan | Bir xil `InvalidCredentialsError` xabari |
| Kuchsiz parollar (A07:2021) | Oldini olingan | Minimal uzunlik va murakkablik siyosati |
| Yarim bajarilgan buyurtma | Oldini olingan | Unit of Work, rollback, hodisalar commit'dan keyin |
| Ortiqcha DB huquqlari | Tavsiya | Production'da ilova uchun faqat DML huquqli alohida PostgreSQL roli; migratsiyalar boshqa rol bilan |
| Maxfiy sozlamalar | Qisman | `.env` Git'ga qo'shilmaydi (`.gitignore`), faqat `.env.example` bor |

## C. Topshiriladigan natija

- Repository qatlami kodi: `domain/shared/repository.py`, `infrastructure/persistence/generic.py`, `infrastructure/persistence/unit_of_work.py`
- Tranzaksiya testlari: `tests/integration/persistence/test_order_transaction.py`
- Xavfsizlik bo'yicha qisqa hisobot: B bo'limi oxirida
