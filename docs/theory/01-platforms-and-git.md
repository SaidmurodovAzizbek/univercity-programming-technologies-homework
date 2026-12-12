# Topshiriq №1: M1 + A1

**M1 (Nazariy):** Dasturlash texnologiyalariga kirish. Zamonaviy dasturlash paradigmalari, tillar ekotizimi va platformalar (JVM, .NET, Python).
**A1 (Amaliy):** Zamonaviy IDE muhitini sozlash, Git/GitHub bilan loyiha strukturasini shakllantirish.

Talaba F.I.Sh.: ____________________ Guruh: __________ Sana: __________

---

## A. Nazariy qism

### 1. Dasturlash paradigmalari

| Paradigma | Asosiy g'oya | Holat | Tipik tillar |
|-----------|--------------|-------|--------------|
| **Imperativ** | Kompyuterga *qanday* bajarishni qadamma-qadam aytish | O'zgaruvchilar o'zgarib boradi | C, Python, Java |
| **Deklarativ** | *Nima* kerakligini aytish, bajarish usulini tizim tanlaydi | Yashirin | SQL, HTML, Prolog |
| **Obyektga yo'naltirilgan (OOP)** | Ma'lumot va amallar obyektlarda birlashadi | Obyekt ichida yopiq (inkapsulyatsiya) | Java, C#, Python |
| **Funksional** | Sof funksiyalar va ularning kompozitsiyasi | O'zgarmas (immutable) | Haskell, F#, Python, JS |

Zamonaviy tillar odatda **ko'p paradigmali**: Python'da to'rttalasini ham yozish mumkin.

Quyida to'rttala paradigma bitta masalada ko'rsatilgan: juft sonlar kvadratlari yig'indisini topish.

**Imperativ**: sikl va o'zgaruvchan `total`:
```python
total = 0
for n in numbers:
    if n % 2 == 0:
        total += n * n
```

**Deklarativ**: SQL'da natija tasvirlanadi, sikl yo'q:
```sql
SELECT SUM(n * n) FROM nums WHERE n % 2 = 0;
```

**OOP**: ma'lumot (`_numbers`) va amallar bitta sinfda:
```python
class NumberCollection:
    def __init__(self, numbers):
        self._numbers = list(numbers)

    def sum_of_even_squares(self):
        return sum(n * n for n in self._numbers if n % 2 == 0)
```

**Funksional**: `filter → map → reduce`, holat o'zgarmaydi:
```python
reduce(lambda acc, x: acc + x,
       map(lambda n: n * n, filter(lambda n: n % 2 == 0, numbers)), 0)
```

BookHub backend'ida bu paradigmalar birga ishlatiladi:
- **OOP**: domen modeli va servislar sinflar ko'rinishida.
- **Deklarativ**: SQL so'rovlar, Pydantic sxemalar, FastAPI marshrut dekoratorlari.
- **Funksional**: kolleksiyalarni comprehension va `map`/`filter` bilan qayta ishlash.
- **Imperativ**: use case ichidagi qadamlar ketma-ketligi.

### 2. JVM, .NET (CLR) va CPython ishga tushirish modellari

| Bosqich | JVM (Java) | .NET CLR (C#) | CPython (Python) |
|---------|-----------|---------------|------------------|
| Manba kod | `.java` | `.cs` | `.py` |
| Kompilyatsiya | `javac` → **bytecode** (`.class`) | `csc`/Roslyn → **IL** (CIL), `.dll` | Avtomatik → **bytecode** (`.pyc`, `__pycache__`) |
| Bajarish | JVM: interpretator + **JIT** (HotSpot) | CLR: **JIT** (RyuJIT), ixtiyoriy AOT | **Interpretator** (PVM), stek mashinasi |
| JIT | Ha: "issiq" kod mashina kodiga o'giriladi | Ha: har metod birinchi chaqiruvda | Klassik CPython'da yo'q; 3.13 dan eksperimental JIT |
| Xotira | Garbage Collector | Garbage Collector | Reference counting + GC (sikllar uchun) |

- **Kompilyatsiya**: manba kodni boshqa ko'rinishga (bytecode/IL yoki mashina kodi) bir marta o'girish.
- **Bytecode / IL**: platformadan mustaqil oraliq kod. "Bir marta yoz, hamma joyda ishlat" g'oyasi shunga tayanadi.
- **Interpretatsiya**: oraliq kodni buyruqma-buyruq bajarish. Tez ishga tushadi, lekin sekinroq ishlaydi.
- **JIT (Just-In-Time)**: dastur ishlayotgan paytda tez-tez chaqiriladigan kodni mashina kodiga kompilyatsiya qilish. Interpretatsiyaning moslashuvchanligi va kompilyatsiyaning tezligini birlashtiradi.

Python'da bytecode'ni ko'rish mumkin:
```python
import dis
dis.dis(lambda n: n * n)   # LOAD_FAST, BINARY_OP, RETURN_VALUE ...
```

### 3. Statik va dinamik tiplash

| | Statik (Java, C#) | Dinamik (Python, JS) |
|--|------------------|----------------------|
| Tip qachon tekshiriladi | Kompilyatsiya vaqtida | Bajarilish vaqtida |
| **Afzalliklari** | Xatolar erta topiladi; IDE avtoto'ldirish va refaktoring kuchli; kompilyator optimallashtira oladi; kod o'zini hujjatlaydi | Tez prototiplash; kam kod; duck typing va moslashuvchanlik; skript va ma'lumot tahlili uchun qulay |
| **Kamchiliklari** | Ko'proq kod (verbose); o'rganish qiyinroq; prototiplash sekinroq | Tip xatolari faqat ishlaganda chiqadi; katta loyihada refaktoring xavfli; sekinroq |

Python'da **type hints** + **mypy/pyright** orqali statik tekshiruvni qo'shish mumkin (gradual typing).
BookHub'da ham shu usul ishlatilgan, FastAPI esa type hints asosida so'rovlarni validatsiya qiladi:
```python
def create_app(settings: Settings | None = None) -> FastAPI: ...
```

Python **dinamik**, lekin **kuchli** tiplangan: `"1" + 1` xato beradi. JavaScript'da esa `"11"` qaytadi.

### 4. Platformalar ekotizimi: paket menejerlari, kutubxonalar, freymvorklar

| | JVM | .NET | Python |
|--|-----|------|--------|
| Paket menejeri | Maven, Gradle | NuGet (`dotnet add package`) | pip (+ uv, Poetry) |
| Markaziy ombor | Maven Central | nuget.org | PyPI |
| Loyiha fayli | `pom.xml`, `build.gradle` | `.csproj` | `pyproject.toml` |
| Mashhur freymvorklar | Spring Boot, Hibernate | ASP.NET Core, EF Core | FastAPI, Django, SQLAlchemy |

- **Paket menejeri** bog'liqliklarni yuklab oladi, versiyalarni boshqaradi va tranzitiv bog'liqliklarni hal qiladi. Natija takrorlanuvchan bo'ladi, ya'ni boshqa kompyuterda ham xuddi shunday yig'iladi.
- **Kutubxona**: chaqirib ishlatiladigan tayyor kod (masalan, `requests`, `bcrypt`). Boshqaruv sizda.
- **Freymvork**: ilova "skeleti", u sizning kodingizni o'zi chaqiradi (*Inversion of Control*). Masalan, FastAPI endpoint funksiyangizni HTTP so'rov kelganda chaqiradi.
- BookHub'da bog'liqliklar `backend/pyproject.toml` da:
  - asosiy: `fastapi`, `uvicorn`, `pydantic-settings`;
  - ishlab chiqish uchun: `pytest`, `httpx2`, `ruff`.

  Ular virtual muhitga (`.venv`) `pip install -e ".[dev]"` buyrug'i bilan o'rnatiladi.

### 5. Mini-tadqiqot: onlayn kutubxona backend'i uchun platforma tanlash

**Tanlov: Python (FastAPI + SQLAlchemy + PostgreSQL)**

**Loyiha.** BookHub — onlayn kutubxona. Uning vazifalari:
- kitoblar katalogi va qidiruv;
- bepul kitoblarni o'qish va yuklab olish;
- pullik kitoblarni sotib olish yoki ijaraga olish;
- JWT autentifikatsiya;
- muqova va PDF fayllarni yuklash;
- xariddan keyin fonda chek yuborish, muddati o'tgan ijaralarni avtomatik yopish.

Kutilayotgan yuklama o'rtacha: soniyasiga yuzlab so'rov. Jamoa kichik, 1–3 dasturchi.

**Nega Python:**

1. **Ishlab chiqish tezligi.** Python kodi Java/C# ga nisbatan qisqa. Kichik jamoa uchun funksiyalarni tez chiqarish xom ishlash tezligidan muhimroq.
2. **FastAPI** — zamonaviy asinxron freymvork:
   - type hints asosida avtomatik validatsiya (Pydantic);
   - Swagger/OpenAPI hujjati avtomatik yaratiladi;
   - `async/await` ma'lumotlar bazasi, fayl va tashqi API bilan ishlashda yuqori samaradorlik beradi.

   Kutubxona backend'i asosan **I/O-bound**: vaqtining ko'p qismi bazani, diskni va tarmoqni kutish bilan o'tadi. Shuning uchun Python'ning CPU tezligi bu yerda hal qiluvchi emas.
3. **Ekotizim.** Kerakli kutubxonalarning hammasi PyPI'da bor:
   - SQLAlchemy (ORM) + Alembic (migratsiya);
   - PyJWT, argon2/bcrypt (autentifikatsiya va xavfsizlik);
   - Pillow (muqova thumbnail'lari), pypdf (PDF metadata);
   - Celery, RQ yoki APScheduler (fon vazifalari);
   - pytest (test), Docker uchun rasmiy `python:3.12-slim` image.
4. **Kelajakdagi imkoniyatlar.** "Sizga yoqishi mumkin" tavsiyalari, matndan qidiruv va o'qish statistikasi kabi vazifalar Python'da (scikit-learn, pandas) eng qulay. Ular bitta tilda qoladi.
5. **O'rganish va bozor.** Python o'rganish uchun oson, hujjatlari boy va jamoasi katta. Mahalliy bozorda ham Python backend dasturchilarga talab yuqori.

**Muqobillar bilan solishtirish:**

| Mezon | Python (FastAPI) | JVM (Spring Boot) | .NET (ASP.NET Core) |
|-------|------------------|-------------------|---------------------|
| Ishlab chiqish tezligi | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ |
| Xom ishlash tezligi | ⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| Kod hajmi | Kam | Ko'p | O'rtacha |
| Enterprise vositalari | O'rtacha | Juda kuchli | Juda kuchli |
| ML/ma'lumot integratsiyasi | Eng yaxshi | Cheklangan | Cheklangan |
| Ko'p oqimlilik (CPU) | GIL cheklovi | Kuchli | Kuchli |

**Kamchiliklar va ularni yumshatish:**
- **GIL va CPU tezligi.** CPU-og'ir vazifalar (rasm qayta ishlash, ommaviy import) uchun `ThreadPoolExecutor`, `multiprocessing` yoki fon worker'lari ishlatiladi. Gorizontal masshtablash ham mumkin: Docker'da bir nechta uvicorn worker.
- **Dinamik tiplash xatolari.** Bu xavf type hints, Pydantic validatsiya, ruff va pytest testlari bilan kamaytiriladi.
- **Juda yuqori yuklama.** Soniyasiga o'n minglab so'rovda Java yoki .NET afzalroq bo'lishi mumkin. Lekin bu loyiha miqyosida bunday ehtiyoj yo'q. Kerak bo'lsa, og'ir qismni alohida mikroxizmatga ajratish mumkin.

**Xulosa.** Kichik jamoa, I/O-bound yuklama va tez rivojlanish talab qilinadigan onlayn kutubxona uchun **Python + FastAPI** eng maqbul tanlov: kam kod bilan tez natija beradi, ekotizimi to'liq. Asosiy kamchiligi (CPU tezligi) esa arxitektura yo'li bilan hal qilinadi.

---

## B. Amaliy qism

### Vazifa 1 (Asosiy): platforma va IDE

| Vosita | Versiya |
|--------|---------|
| Python | 3.12.8 |
| Git | 2.54.0 |
| FastAPI | 0.168.0 |
| pytest | 9.2.0 |
| ruff | 0.17.7 |
| IDE | VS Code / PyCharm *(skrinshotga qarang)* |

![Python va Git versiyalari](../screenshots/01-versions.png)
![IDE](../screenshots/01-ide.png)

### Vazifa 2 (O'rta): Git sozlamalari va GitHub repozitoriy

```bash
git config --global user.name  "SaidmurodovAzizbek"
git config --global user.email "<email>"
ssh-keygen -t ed25519 -C "<email>"
ssh -T git@github.com
```

`~/.ssh/id_ed25519.pub` kaliti GitHub → Settings → SSH and GPG keys bo'limiga qo'shilgan.
Repozitoriyda `README.md`, `.gitignore` (Python, macOS, IDE) va `LICENSE` (MIT) fayllari bor.

![SSH tekshiruvi](../screenshots/01-ssh.png)

### Vazifa 3 (Murakkab): struktura, branch'lar va Pull Request'lar

```
.
├── backend/
│   ├── src/bookhub/
│   │   ├── api/routes/health.py
│   │   ├── api/router.py
│   │   ├── core/config.py
│   │   └── main.py
│   ├── tests/api/test_health.py
│   ├── .env.example
│   └── pyproject.toml
├── docs/
│   ├── roadmap.md
│   ├── theory/
│   └── screenshots/
├── README.md  .gitignore  LICENSE
```

Backend ishga tushadi: `GET /api/v1/health` → `{"status": "ok", ...}`. Swagger `/docs` manzilida ochiladi.

**Branch'lar:**

| Branch | Mazmuni |
|--------|---------|
| `main` | Barqaror holat |
| `develop` | Ishchi branch |
| `feature/repository-setup` | LICENSE, ignore qoidalari, README, loyiha rejasi |
| `feature/backend-skeleton` | FastAPI ilova, sozlamalar, `/health`, testlar |
| `feature/theory-platforms-and-git` | Shu hisobot |

Har bir feature branch `develop`ga alohida **Pull Request** orqali qo'shilgan. Keyin `develop` → `main`.

**Commit'lar** Conventional Commits formatida:
```
chore: add MIT license and editor ignore rules
docs: describe BookHub project in README
docs: add development roadmap and architecture principles
chore(backend): add project configuration and environment template
feat(core): add environment-based settings and application factory
feat(api): add versioned API router with health check endpoint
test(api): cover health check endpoint
docs(theory): answer questions on paradigms, runtimes, typing and ecosystems
docs(theory): justify Python and FastAPI for the online library backend
docs(theory): add practical part report for platforms and git
```

![Pull Request'lar](../screenshots/01-pull-requests.png)
![Commit tarixi](../screenshots/01-git-log.png)

## C. Topshiriladigan natija

- GitHub repozitoriy: https://github.com/SaidmurodovAzizbek/univercity-programming-technologies-homework
- Muhit skrinshotlari: `docs/screenshots/01-*.png`
- Commit tarixi: `git log --oneline --graph --all`
