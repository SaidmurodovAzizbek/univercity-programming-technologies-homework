# Topshiriq №6: M6 + A6

**M6 (Nazariy):** Ma'lumotlar bilan ishlash texnologiyalari. ORM (Object-Relational Mapping) texnologiyasi va uning afzalliklari.
**A6 (Amaliy):** ORM vositalari (Hibernate / Entity Framework / SQLAlchemy) orqali MB bilan bog'lanish va migratsiyalar.

Talaba F.I.Sh.: Saidmurodov Azizbek Guruh: DIM-24

---

## A. Nazariy qism

### 1. ORM va «object-relational impedance mismatch»

**ORM** (Object-Relational Mapping) — dasturdagi obyektlarni relyatsion bazadagi jadval qatorlariga va aksincha avtomatik o'giruvchi texnologiya. Dasturchi SQL yozish o'rniga obyektlar bilan ishlaydi: `session.add(book)`, `session.get(BookRecord, id)`. ORM esa kerakli `INSERT`/`SELECT` so'rovlarini yaratadi.

Mashhur ORM'lar: SQLAlchemy va Django ORM (Python), Hibernate (Java), Entity Framework Core (.NET), Prisma va TypeORM (Node.js).

**Impedance mismatch** — obyektli model va relyatsion model tabiatan farq qiladi, shuning uchun ularni bir-biriga o'girish qiyin:

| Jihat | Obyektli dunyo | Relyatsion dunyo |
|-------|----------------|------------------|
| Bog'lanish | Havola (`book.authors` — obyektlar ro'yxati) | Tashqi kalit (FK) va JOIN |
| M:N | Ikki tomonda ro'yxat | Alohida oraliq jadval (`book_authors`) |
| Meros | `PdfEdition(BookEdition)` | Merosni bilmaydi: single table, joined yoki table-per-class strategiyasi kerak |
| Identifikatsiya | `is` (xotiradagi manzil) va `==` | Birlamchi kalit (PK) |
| Inkapsulyatsiya | Yopiq maydonlar, metodlar | Hamma ustunlar ochiq, xulq yo'q |
| Granulyarlik | Kichik value object'lar (`Money`) | Ustunlar: `price_minor` + `currency` |
| Navigatsiya | `order.items[0].book.title` — graf bo'yicha yurish | Har bir qadam yangi so'rov yoki JOIN |

BookHub'da bu farq aniq ko'rinadi:
- `BookEdition` merosi `book_editions` jadvalida **single table** usulida saqlanadi (`format` ustuni va formatga xos nullable ustunlar);
- `Money` ikki ustunga bo'linadi;
- domen obyektlari (`Book`) va ORM yozuvlari (`BookRecord`) alohida, ular orasida `mappers.py` turadi.

### 2. ORM'ning afzalliklari va kamchiliklari

**Afzalliklari:**
- **Unumdorlik.** CRUD uchun qo'lda SQL yozish shart emas, kod kamroq.
- **Xavfsizlik.** So'rovlar parametrlangan bo'ladi, SQL injection xavfi kamayadi.
- **Ko'chuvchanlik.** Bir xil kod SQLite (testlar) va PostgreSQL'da (production) ishlaydi.
- **Tiplar va IDE yordami.** `Mapped[str]`, avtomatik to'ldirish, refaktoring.
- **Unit of Work va identity map.** O'zgarishlar kuzatiladi va bitta tranzaksiyada yoziladi; bitta qator sessiyada bitta obyekt bo'ladi.
- **Migratsiyalar.** Alembic modeldan sxema o'zgarishlarini avtomatik aniqlaydi.

**Kamchiliklari:**
- **N+1 muammosi.** 1 ta so'rov bilan N ta kitob olinadi, keyin har biri uchun mualliflar alohida yuklanadi: jami N+1 so'rov. Ishlab chiqishda sezilmaydi, production'da esa sekinlashtiradi.
- **Performance.** Yaratilgan SQL har doim optimal emas; obyektlarni yaratish va o'zgarishlarni kuzatish xotira va CPU sarflaydi. Ommaviy (bulk) amallar to'g'ridan-to'g'ri SQL'da tezroq.
- **Yashirin so'rovlar.** `book.authors` oddiy atributga o'xshaydi, lekin bazaga murojaat qilishi mumkin.
- **Abstraksiya "teshiladi".** Murakkab hisobotlar, window funksiyalar, CTE uchun baribir SQL bilish kerak.
- **O'rganish narxi.** Sessiya hayot sikli, `expire_on_commit`, cascade qoidalari.

### 3. Lazy/Eager loading va kesh darajalari

**Lazy loading** — bog'langan ma'lumot unga birinchi marta murojaat qilinganda yuklanadi. Kerak bo'lmasa so'rov ketmaydi, lekin sikl ichida N+1 ga olib keladi. SQLAlchemy'da standart `lazy="select"`.

**Eager loading** — bog'langan ma'lumot asosiy so'rov bilan birga oldindan yuklanadi:

| Usul | SQL | Qachon qulay |
|------|-----|-------------|
| `joinedload` | Bitta `LEFT JOIN` | N:1 va kichik 1:N (masalan, element → buyurtma) |
| `selectinload` | 2-so'rov: `WHERE book_id IN (...)` | 1:N va M:N kolleksiyalar: qatorlar ko'paymaydi |
| `contains_eager` | Qo'lda yozilgan JOIN natijasidan to'ldiradi | Filtr va yuklash bitta JOIN'da bo'lsa |

**Kesh darajalari:**
- **1-darajali kesh** (identity map) — bitta sessiya ichida. `session.get(BookRecord, id)` ikkinchi marta bazaga murojaat qilmaydi, bitta qator uchun bitta obyekt qaytaradi. Sessiya yopilsa, kesh ham yo'qoladi. Hibernate'da `Session`, EF'da `DbContext`.
- **2-darajali kesh** — sessiyalar va so'rovlar orasida umumiy (jarayon yoki klaster darajasida). Hibernate'da Ehcache yoki Infinispan orqali yoqiladi. SQLAlchemy'da o'rnatilgan 2-darajali kesh yo'q, uni Redis kabi tashqi kesh bilan servis qatlamida qilish tavsiya etiladi (7-qadam). Asosiy xavf — eskirgan (stale) ma'lumot, shuning uchun invalidatsiya siyosati kerak.

### 4. Code-First va Database-First; migratsiya vazifasi

| | Code-First | Database-First |
|--|-----------|----------------|
| Haqiqat manbai | Koddagi model sinflari | Mavjud baza sxemasi |
| Jarayon | Model → migratsiya → baza | Baza → sinflarni generatsiya qilish (`sqlacodegen`, EF `Scaffold-DbContext`) |
| Qachon | Yangi loyiha, jamoa kodni boshqaradi | Eski (legacy) baza, DBA sxemani boshqaradi |
| Afzallik | Sxema Git'da versiyalanadi, review qilinadi | Mavjud baza bilan aniq mos, DBA nazorati |
| Kamchilik | Murakkab DB obyektlari (trigger, partition) qo'lda yoziladi | Sinflar qayta generatsiya qilinganda qo'lda kiritilgan o'zgarishlar yo'qolishi mumkin |

BookHub **Code-First**: `models.py` asosiy manba, Alembic migratsiyalari undan olinadi.

**Migratsiyaning vazifasi:**
- baza sxemasini kod bilan birga **versiyalash**;
- o'zgarishni barcha muhitlarda (dev, test, production) **bir xil va takrorlanadigan** tarzda qo'llash;
- mavjud ma'lumotlarni yo'qotmasdan sxemani o'zgartirish;
- kerak bo'lsa **orqaga qaytarish** (`downgrade`).

Alembic `alembic_version` jadvalida joriy reviziyani saqlaydi va faqat qo'llanmagan migratsiyalarni ishlatadi.

### 5. Mini-tadqiqot: Talaba–Kurs–O'qituvchi

**ER diagramma:**
```mermaid
erDiagram
    TEACHERS ||--o{ COURSES : "o'qitadi"
    STUDENTS ||--o{ ENROLLMENTS : ""
    COURSES ||--o{ ENROLLMENTS : ""
    DEPARTMENTS ||--o{ TEACHERS : "ishlaydi"

    DEPARTMENTS {
        int id PK
        varchar name UK
    }
    TEACHERS {
        int id PK
        int department_id FK
        varchar full_name
        varchar email UK
    }
    COURSES {
        int id PK
        int teacher_id FK
        varchar title
        int credits
    }
    STUDENTS {
        int id PK
        varchar full_name
        varchar group_name
    }
    ENROLLMENTS {
        int student_id PK, FK
        int course_id PK, FK
        date enrolled_at
        int grade
    }
```

**ORM entity'lariga xaritalash:**
- **One-to-many (O'qituvchi → Kurslar).** FK "ko'p" tomonda (`courses.teacher_id`) turadi. Ikki tomonlama navigatsiya `back_populates` bilan beriladi:
  ```python
  class Teacher(Base):
      courses: Mapped[list["Course"]] = relationship(back_populates="teacher")

  class Course(Base):
      teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"))
      teacher: Mapped[Teacher] = relationship(back_populates="courses")
  ```
- **Many-to-many (Talaba ↔ Kurs).**
  - Agar oraliq jadvalda faqat ikki FK bo'lsa, oddiy `Table` va `relationship(secondary=...)` yetarli. BookHub'dagi `book_authors` shunday.
  - Bu yerda esa oraliq jadvalda qo'shimcha ma'lumot bor (`enrolled_at`, `grade`). Shuning uchun u alohida **association object** (`Enrollment`) bo'ladi va M:N ikkita 1:N ga ajraladi:
  ```python
  class Enrollment(Base):
      student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), primary_key=True)
      course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), primary_key=True)
      grade: Mapped[int | None]
      student: Mapped["Student"] = relationship(back_populates="enrollments")
      course: Mapped["Course"] = relationship(back_populates="enrollments")
  ```
- **Kalitlar va cheklovlar.**
  - `ENROLLMENTS` da kompozit PK bitta talabaning bitta kursga ikki marta yozilishiga yo'l qo'ymaydi.
  - O'qituvchi o'chirilganda kurslar uchun `ondelete="RESTRICT"` yoki `SET NULL` tanlanadi.

---

## B. Amaliy qism

Barcha o'zgarishlar `feature/orm-persistence` branch'ida:

```
089d027 feat(catalog): add validated isbn to books
3db5f79 feat(accounts): persist wallet changes through user repository save
c48d88a feat(persistence): add sqlalchemy engine, session factory and orm models
5a233c6 feat(persistence): add domain mappers and sqlalchemy repositories
8e9d526 feat(db): add alembic with initial schema, isbn and index migrations
6cb7421 feat(db): add idempotent seed data
28495f3 perf(catalog): load book relations with selectinload to avoid n+1 queries
```

### Vazifa 1 (Asosiy): ORM va bazani ulash

- ORM: **SQLAlchemy 2.0** (`Mapped[...]` tipli deklarativ modellar).
- Baza: standart holatda SQLite; PostgreSQL uchun `pip install -e ".[postgres]"` va URL'ni o'zgartirish yetarli.
- Konfiguratsiya `.env` orqali boshqariladi (`Settings`, `BOOKHUB_` prefiksi):
  ```
  BOOKHUB_DATABASE_URL=sqlite:///./bookhub.db
  BOOKHUB_DATABASE_URL=postgresql+psycopg://bookhub:secret@localhost:5432/bookhub
  BOOKHUB_DATABASE_ECHO=false
  ```
- `infrastructure/persistence/database.py`:
  - `create_database_engine()` SQLite uchun `PRAGMA foreign_keys=ON` ni yoqadi;
  - `create_session_factory()` sessiya fabrikasini qaytaradi;
  - constraint nomlash konvensiyasi migratsiyalarda nomlarni barqaror qiladi.
- `UtcDateTime` tipi vaqtni doim UTC'da saqlaydi va qaytaradi (SQLite timezone saqlamaydi).

### Vazifa 2 (O'rta): Entity'lar va bog'lanishlar

9 ta jadval: `users`, `authors`, `genres`, `books`, `book_authors`, `book_genres`, `book_editions`, `orders`, `order_items`. To'liq diagramma: [er-diagram.md](../diagrams/er-diagram.md).

| Topshiriqda | BookHub'da |
|-------------|------------|
| User | `UserRecord` (`users`) |
| Product | `BookRecord` (`books`) |
| Order | `OrderRecord` (`orders`): bitta to'lov cheki |
| OrderItem | `OrderItemRecord` (`order_items`): bitta kitob, narx, ijara muddati |
| One-to-Many | `orders` → `order_items`, `books` → `book_editions` |
| Many-to-Many | `books` ↔ `authors`, `books` ↔ `genres` |

Domen qatlami ORM'ni bilmaydi:
- `SqlAlchemyBookRepository`, `SqlAlchemyUserRepository`, `SqlAlchemyPurchaseRepository` 2-qadamdagi `Protocol` interfeyslarini amalga oshiradi;
- `mappers.py` domen obyektlari va yozuvlar orasida o'giradi;
- natijada `CheckoutService` hech o'zgarishsiz SQL bazada ishlaydi (`test_checkout_service_works_with_sql_repositories`).

### Vazifa 3 (Murakkab): Migratsiyalar, seed va N+1

**3 ta alohida migratsiya** (`backend/migrations/versions/`):

| Reviziya | Fayl | Nima qiladi |
|----------|------|-------------|
| `0001` | `0001_initial_schema.py` | 9 ta jadval, PK/FK/UK |
| `0002` | `0002_add_book_isbn.py` | `books.isbn` ustuni + unikal indeks |
| `0003` | `0003_add_lookup_indexes.py` | `ix_books_title`, `ix_order_items_book_id`, `ix_orders_user_id_paid_at` |

```bash
cd backend
alembic upgrade head
alembic check            # No new upgrade operations detected.
python scripts/seed_database.py
python scripts/demo_n_plus_one.py
```

`test_migrations.py` testlari:
- `upgrade head` dan keyingi sxema ORM modellari bilan to'liq mos (`compare_metadata == []`);
- `isbn` ustuni aynan `0002` da paydo bo'ladi;
- `downgrade base` hamma jadvalni o'chiradi.

**Seed** (`infrastructure/persistence/seed.py`):
- 8 ta o'zbek adabiyoti kitobi, 5 ta muallif, 4 ta janr, 3 ta o'quvchi;
- xaridlar haqiqiy `CheckoutService` orqali yaratiladi: 3 ta kitob sotib olinadi, 1 tasi 7 kunlik ijaraga olinadi;
- qayta ishga tushirilsa hech narsa qo'shmaydi (idempotent).

**N+1 muammosi: «oldin/keyin»**

*Oldin* — lazy loading:
```python
for record in session.scalars(select(BookRecord)):
    authors = [author.full_name for author in record.authors]
```
SQL log (`BOOKHUB_DATABASE_ECHO=true` yoki `QueryCounter`) natijasi:
```
SELECT books.* FROM books
SELECT authors.* FROM authors, book_authors WHERE ? = book_authors.book_id AND ...
SELECT authors.* FROM authors, book_authors WHERE ? = book_authors.book_id AND ...
... (har bir kitob uchun yana bittadan)
Lazy loading: 9 ta SQL so'rov (1 + N)
```

*Keyin* — `selectinload`:
```python
select(BookRecord).options(
    selectinload(BookRecord.authors),
    selectinload(BookRecord.genres),
    selectinload(BookRecord.editions),
)
```
```
SELECT books.* FROM books ORDER BY books.title
SELECT ... FROM book_genres JOIN genres ... WHERE book_genres.book_id IN (...)
SELECT ... FROM book_editions WHERE book_editions.book_id IN (...)
SELECT ... FROM book_authors JOIN authors ... WHERE book_authors.book_id IN (...)
selectinload: 4 ta SQL so'rov, 8 ta kitob
```

| Kitoblar soni | Lazy (faqat mualliflar) | `selectinload` (mualliflar + janrlar + formatlar) |
|---------------|-------------------------|---------------------------------------------------|
| 5 | 6 | 4 |
| 8 (seed) | 9 | 4 |
| 20 | 21 | 4 |
| 1000 | 1001 | 4 |

Bu `test_n_plus_one.py` da isbotlangan:
- lazy usulda so'rovlar soni `1 + N` ga teng;
- optimallashtirilgan repozitoriyda N qanday bo'lmasin, doim 4 ta.

Xaridlar ro'yxatida esa element → buyurtma (N:1) bog'lanishi uchun `join` + `contains_eager` ishlatilgan: bitta so'rov.

**Testlar:** jami 147 ta.
- 20 ta yangi test, shundan 16 tasi integratsion: `tests/integration/persistence/`.
- 4 ta ISBN unit testi.

## C. Topshiriladigan natija

- Loyiha kodi: `backend/src/bookhub/infrastructure/persistence/`
- Migratsiya fayllari: `backend/migrations/versions/`
- ER diagramma: [docs/diagrams/er-diagram.md](../diagrams/er-diagram.md)
- N+1 «oldin/keyin» tahlili: B.3 bo'limi
