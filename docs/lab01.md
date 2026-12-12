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

Har bir paradigma uchun misol bitta masalada ko'rsatilgan: juft sonlar kvadratlari yig'indisi
(to'liq kod: [`src/dt_labs/lab01/paradigms.py`](../src/dt_labs/lab01/paradigms.py)).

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

To'rttala variant bir xil natija berishi testlarda tekshirilgan: [`tests/test_lab01_paradigms.py`](../tests/test_lab01_paradigms.py).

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
Bu loyihada ham shu usul ishlatilgan:
```python
def sum_even_squares_imperative(numbers: Iterable[int]) -> int: ...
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
- Bu loyihada bog'liqliklar `pyproject.toml` da, virtual muhit esa `.venv` da. `pip install -e ".[dev]"` buyrug'i pytest va ruff'ni o'rnatadi.

### 5. Mini-tadqiqot: onlayn do'kon backend'i uchun platforma tanlash

**Tanlov: Python (FastAPI + SQLAlchemy + PostgreSQL)**

**Loyiha talablari.** Onlayn do'kon backend'i quyidagilarni bajaradi:
- mahsulotlar katalogi, savat va buyurtmalar;
- foydalanuvchi autentifikatsiyasi (JWT);
- rasm yuklash;
- buyurtmadan keyin fonda email yuborish.

Kutilayotgan yuklama o'rtacha: soniyasiga yuzlab so'rov. Jamoa kichik, 1–3 dasturchi.

**Nega Python:**

1. **Ishlab chiqish tezligi.** Python kodi Java/C# ga nisbatan qisqa. Kichik jamoa uchun bozorga chiqish tezligi bu yerda xom ishlash tezligidan muhimroq.
2. **FastAPI** — zamonaviy asinxron freymvork:
   - type hints asosida avtomatik validatsiya (Pydantic);
   - Swagger/OpenAPI hujjati avtomatik yaratiladi;
   - `async/await` I/O bilan bog'liq ishlarda (DB, tashqi API) yuqori samaradorlik beradi.

   Do'kon backend'i asosan **I/O-bound**: vaqtining ko'p qismi bazani va tarmoqni kutish bilan o'tadi. Shuning uchun Python'ning CPU tezligi bu yerda hal qiluvchi emas.
3. **Ekotizim.** Kerakli kutubxonalarning hammasi PyPI'da bor:
   - SQLAlchemy (ORM) + Alembic (migratsiya);
   - `python-jose`/PyJWT, `passlib`/`bcrypt` (autentifikatsiya va xavfsizlik);
   - Pillow (rasmni qayta ishlash), Celery/RQ (fon vazifalari);
   - pytest (test), Docker uchun rasmiy `python:3.12-slim` image.
4. **Kelajakdagi imkoniyatlar.** Tavsiya tizimi, narx tahlili kabi ML va ma'lumot tahlili vazifalari ham Python'da (pandas, scikit-learn) eng qulay. Ular bitta tilda qoladi.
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
- **GIL va CPU tezligi.** CPU-og'ir vazifalar (rasm siqish) uchun `multiprocessing` yoki fon worker'lari (Celery) ishlatiladi. Gorizontal masshtablash ham mumkin: Docker'da bir nechta uvicorn worker.
- **Dinamik tiplash xatolari.** Bu xavf type hints, mypy, Pydantic validatsiya va pytest testlari bilan kamaytiriladi.
- **Juda yuqori yuklama.** Soniyasiga o'n minglab so'rovda Java yoki .NET afzalroq bo'lishi mumkin. Lekin bu loyiha miqyosida bunday ehtiyoj yo'q. Kerak bo'lsa, og'ir qismni alohida mikroxizmatga ajratish mumkin.

**Xulosa.** Kichik jamoa, I/O-bound yuklama va tez rivojlanish talab qilinadigan onlayn do'kon uchun **Python + FastAPI** eng maqbul tanlov: kam kod bilan tez natija beradi, ekotizimi to'liq. Asosiy kamchiligi (CPU tezligi) esa arxitektura yo'li bilan hal qilinadi. Shu sababli kursning keyingi topshiriqlari (6–15) ham shu platformada bajariladi.
