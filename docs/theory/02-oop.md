# Topshiriq №2: M2 + A2

**M2 (Nazariy):** Obyektga yo'naltirilgan dasturlash (OOP) chuqurlashtirilgan asoslari: inkapsulyatsiya, vorislik, polimorfizm va abstraksiya.
**A2 (Amaliy):** OOP tamoyillari (abstraksiya, polimorfizm, interfeyslar) asosida modulli tizim yaratish.

Talaba F.I.Sh.: Saidmurodov Azizbek Guruh: DIM-24

---

## A. Nazariy qism

### 1. OOP'ning to'rt ustuni

| Tamoyil | Mazmuni | Hayotiy misol | BookHub'dagi misol |
|---------|---------|---------------|--------------------|
| **Inkapsulyatsiya** | Obyekt holatini yashirish, unga faqat nazorat qilinadigan metodlar orqali kirish | Bankomat: hisobingizdagi pulni to'g'ridan-to'g'ri o'zgartira olmaysiz, faqat "yechish" va "to'ldirish" tugmalari bor | `Wallet` sinfi: `_balance` yopiq, o'zgarishi faqat `top_up()` va `withdraw()` orqali, manfiy qoldiq mumkin emas |
| **Vorislik** | Yangi sinf mavjud sinfning xususiyat va xulqini meros oladi | Har qanday avtomobil "transport vositasi": g'ildiragi bor, harakatlanadi | `CardPayment`, `WalletPayment`, `GiftCardPayment` sinflari `PaymentMethod` dan meros oladi |
| **Polimorfizm** | Bir xil interfeys orqali turli obyektlar o'zicha ishlaydi | "To'lash" so'rovini karta, naqd pul yoki telefon har xil bajaradi | `PurchaseService` faqat `payment_method.pay(price)` ni chaqiradi; qaysi usul ekanini bilmaydi |
| **Abstraksiya** | Muhim narsani ko'rsatib, tafsilotlarni yashirish | Avtomobil haydovchisi rul va pedaldan foydalanadi, dvigatel ichini bilishi shart emas | Abstrakt `BookEdition`: "o'qish vaqti" va "fayl hajmi" bor, lekin har format ularni o'zicha hisoblaydi |

```python
class Wallet:
    def __init__(self, balance: Money | None = None) -> None:
        self._balance = balance or Money.zero()

    @property
    def balance(self) -> Money:
        return self._balance

    def withdraw(self, amount: Money) -> None:
        if self._balance < amount:
            raise InsufficientFundsError(...)
        self._balance -= amount
```

### 2. Abstrakt sinf va interfeys

| Mezon | Abstrakt sinf | Interfeys |
|-------|---------------|-----------|
| Maqsad | Umumiy asos: "nima" + qisman "qanday" | Shartnoma: faqat "nima qila oladi" |
| Holat (maydonlar) | Bo'lishi mumkin | Yo'q (faqat konstanta) |
| Tayyor metodlar | Bo'lishi mumkin | Klassik ma'noda yo'q (Java 8+ `default` metodlar istisno) |
| Konstruktor | Bor | Yo'q |
| Ko'p merosxo'rlik | Java/C# da bitta sinf | Bir nechta interfeysni amalga oshirish mumkin |
| Munosabat | "is-a" (*bu — shu turdagi narsa*) | "can-do" (*bu narsa shuni qila oladi*) |
| Python'da | `abc.ABC` + `@abstractmethod` | `typing.Protocol` (strukturaviy, "duck typing") |

**Qachon qaysi biri:**
- **Abstrakt sinf**: sinflar yaqin qarindosh bo'lsa va umumiy kod yoki holat bo'lsa. BookHub'da `PaymentMethod.pay()` hamma usul uchun umumiy: summani tekshiradi va chek yaratadi. Merosxo'r faqat `_charge()` ni yozadi (Template Method).
- **Interfeys**: turli, bir-biriga bog'liq bo'lmagan sinflardan faqat bir xil xulq kerak bo'lsa. BookHub'da `BookRepository`, `UserRepository`, `PurchaseRepository` `Protocol` sifatida yozilgan. Servis xotiradagi yoki SQLAlchemy repozitoriysi bilan ishlashini bilmaydi.

```python
class BookRepository(Protocol):
    def add(self, book: Book) -> None: ...
    def get(self, book_id: UUID) -> Book | None: ...
    def list_all(self) -> list[Book]: ...
```

### 3. Kompozitsiya va vorislik

| | Vorislik ("is-a") | Kompozitsiya ("has-a") |
|--|-------------------|------------------------|
| Bog'lanish | Kompilyatsiya vaqtida qat'iy | Ishlash vaqtida almashtiriladi |
| Bog'liqlik | Kuchli: ota sinfdagi o'zgarish barcha bolalarga ta'sir qiladi | Kuchsiz: faqat ochiq interfeys orqali |
| Qayta ishlatish | Ierarxiya bo'yicha | Istalgan kombinatsiyada |
| Xavf | "Mo'rt asos sinf", chuqur ierarxiya, keraksiz metodlar meros bo'ladi | Ko'proq delegatsiya kodi |

**"Composition over inheritance"** qoidasi quyidagilarga tayanadi:
1. **Kuchsiz bog'liqlik**: obyektlar bir-birining ichini bilmaydi, faqat interfeysini biladi.
2. **Moslashuvchanlik**: xulqni ishlash vaqtida almashtirish mumkin (Strategy pattern).
3. **Kombinatsion portlashdan qochish**: `ElectricSportsCar`, `PetrolSportsCar`, `ElectricTruck` kabi sinflar o'rniga `Car` + `Engine` + `Body`.
4. **LSP xavfini kamaytirish**: merosxo'r ota sinf va'dalarini buzmaydi, chunki meros umuman yo'q.

BookHub'dagi misollar:
- `User` **ichida** `Wallet` bor (kompozitsiya). `User` `Wallet` dan meros olmaydi.
- `Book` **ichida** `BookEdition` lar to'plami bor.
- `WalletPayment` `Wallet` ni o'z ichiga oladi va unga ishni topshiradi (delegatsiya).
- Vorislik faqat haqiqiy "is-a" munosabatda ishlatilgan: `CardPayment` **bu** `PaymentMethod`.

### 4. Statik (overload) va dinamik (override) polimorfizm

| | Statik — overloading | Dinamik — overriding |
|--|----------------------|----------------------|
| Qachon tanlanadi | Kompilyatsiya vaqtida | Bajarilish vaqtida |
| Qanday | Bir sinfda bir xil nomli, lekin turli parametrli metodlar | Merosxo'r ota sinf metodini qayta yozadi |
| Imzo | Har xil | Bir xil |
| Misol (Java) | `print(int)`, `print(String)` | `Animal.sound()` → `Dog.sound()` |

Python'da klassik overloading yo'q: bir xil nomli ikkinchi funksiya birinchisini almashtiradi. O'rniga quyidagilar ishlatiladi:
- standart va ixtiyoriy argumentlar: `Money.of(amount, currency="UZS")`;
- `functools.singledispatch`: argument turiga qarab tanlash;
- `typing.overload`: faqat tip tekshiruvchi uchun imzolar.

```python
from functools import singledispatch

@singledispatch
def describe(value: object) -> str:
    return str(value)

@describe.register
def _(value: Money) -> str:
    return f"Narx: {value}"
```

Dinamik polimorfizm (override) BookHub'da:
```python
class PdfEdition(BookEdition):
    def estimated_completion_time(self) -> timedelta:
        return timedelta(minutes=self._page_count * self.MINUTES_PER_PAGE)

class AudioEdition(BookEdition):
    def estimated_completion_time(self) -> timedelta:
        return self._duration
```
`BookEdition.summary()` qaysi format ekanini bilmaydi. To'g'ri metod ishlash vaqtida obyekt turiga qarab tanlanadi.

### 5. Mini-tadqiqot: "Transport" domeni UML sinf diagrammasi

Diagrammada uchta munosabat ko'rsatilgan:
- **vorislik**: `Car`, `Bus`, `ElectricScooter` → abstrakt `Vehicle`;
- **interfeys**: `Refuelable` va `Chargeable`;
- **kompozitsiya**: `Vehicle` ◆— `Engine`, `Car` ◆— `Wheel`.

```mermaid
classDiagram
    direction TB

    class Vehicle {
        <<abstract>>
        -String registrationNumber
        -int maxSpeed
        -Engine engine
        +move(distanceKm) void
        +getRegistrationNumber() String
        +calculateFare(distanceKm)* Money
    }

    class Refuelable {
        <<interface>>
        +refuel(liters) void
        +getFuelLevel() double
    }

    class Chargeable {
        <<interface>>
        +charge(kwh) void
        +getBatteryLevel() int
    }

    class Engine {
        -int powerHp
        -String type
        +start() void
        +stop() void
    }

    class Wheel {
        -int diameterInch
        -double pressure
        +inflate(pressure) void
    }

    class Car {
        -int seats
        -Wheel[4] wheels
        +calculateFare(distanceKm) Money
        +refuel(liters) void
        +getFuelLevel() double
    }

    class Bus {
        -int capacity
        -String routeNumber
        +calculateFare(distanceKm) Money
        +refuel(liters) void
        +getFuelLevel() double
    }

    class ElectricScooter {
        -int batteryLevel
        +calculateFare(distanceKm) Money
        +charge(kwh) void
        +getBatteryLevel() int
    }

    class Driver {
        -String fullName
        -String licenseNumber
        +drive(vehicle) void
    }

    Vehicle <|-- Car
    Vehicle <|-- Bus
    Vehicle <|-- ElectricScooter
    Refuelable <|.. Car
    Refuelable <|.. Bus
    Chargeable <|.. ElectricScooter
    Vehicle *-- "1" Engine : composition
    Car *-- "4" Wheel : composition
    Driver --> Vehicle : association
```

| Munosabat | Belgi | Ma'nosi |
|-----------|-------|---------|
| Vorislik | `<|--` | `Car` **bu** `Vehicle` |
| Interfeysni amalga oshirish | `<|..` | `Bus` yoqilg'i quyish shartnomasini bajaradi |
| Kompozitsiya | `*--` | `Engine` `Vehicle` siz yashamaydi, ular birga yaratiladi va yo'q qilinadi |
| Assotsiatsiya | `-->` | `Driver` transportdan foydalanadi, lekin unga egalik qilmaydi |

`calculateFare()` abstrakt metod (`*` bilan belgilangan). Har bir transport narxni o'zicha hisoblaydi: taksi kilometr bo'yicha, avtobus qat'iy narxda, samokat daqiqa bo'yicha. Bu polimorfizm.

---

## B. Amaliy qism

Amaliy qism BookHub loyihasining domen qatlamida bajarilgan. Kodda topshiriq raqamlari yo'q: modullar professional nomlangan.

### Vazifa 1 (Asosiy): to'lov tizimi moduli

Fayl: `backend/src/bookhub/domain/payments/methods.py`

| Sinf | Vazifasi |
|------|----------|
| `PaymentMethod` (abstrakt) | `pay(amount)`: summani tekshiradi, `_charge()` ni chaqiradi, `PaymentReceipt` qaytaradi |
| `CardPayment` | Karta raqami Luhn algoritmi bilan tekshiriladi, faqat oxirgi 4 raqam ko'rsatiladi, muddati o'tgan karta rad etiladi |
| `WalletPayment` | Foydalanuvchi hamyonidan yechadi. Mablag' yetmasa `PaymentDeclinedError` |
| `GiftCardPayment` | Sovg'a kartasi kodi va qoldig'i bilan ishlaydi |

Topshiriqdagi `CashPayment` o'rniga `GiftCardPayment` olingan, chunki onlayn kutubxonada naqd to'lov yo'q.

Polimorf chaqiruv `PurchaseService.purchase_book()` ichida:
```python
receipt = payment_method.pay(book.price)
```

### Vazifa 2 (O'rta): abstrakt sinf va inkapsulyatsiya

Fayl: `backend/src/bookhub/domain/catalog/editions.py`

Topshiriqdagi `Shape → Circle, Rectangle, Triangle` modeli kutubxona domeniga moslashtirilgan: `BookEdition → PdfEdition, EpubEdition, AudioEdition`.

| Sinf | "Maydon" analogi: `file_size_mb()` | "Perimetr" analogi: `estimated_completion_time()` |
|------|------------------------------------|---------------------------------------------------|
| `PdfEdition` | sahifalar × 150 KB | sahifalar × 2 daqiqa |
| `EpubEdition` | so'zlar × 6 bayt | so'zlar ÷ 200 so'z/daqiqa |
| `AudioEdition` | davomiylik × bitreyt | davomiylik |

Inkapsulyatsiya: `_page_count`, `_word_count`, `_duration`, `_bitrate_kbps` yopiq maydonlar. Ular `@property` (getter) va validatsiyali setter orqali ochiladi. Noto'g'ri qiymat berilsa, `InvalidEditionError` chiqadi.

### Vazifa 3 (Murakkab): modulli tuzilma

```
backend/src/bookhub/
├── domain/                  models + interfaces
│   ├── shared/              Money, Entity, umumiy xatolar
│   ├── catalog/             Book, Author, Genre, BookEdition, BookRepository
│   ├── accounts/            User, Role, Wallet, UserRepository
│   ├── payments/            PaymentMethod va uning turlari, PaymentReceipt
│   └── purchases/           Purchase, PurchaseRepository
├── services/                CatalogService, AccountService, PurchaseService
└── infrastructure/
    └── repositories/        InMemory*Repository
```

- Modullar bir-biriga **interfeyslar** (`Protocol`) orqali bog'langan. `PurchaseService` uchta repozitoriy interfeysiga va `PaymentMethod` abstraksiyasiga bog'liq, konkret sinflarni bilmaydi.
- Hozir xotiradagi repozitoriylar ishlatiladi. 6-qadamda ular SQLAlchemy bilan almashtiriladi, servis kodi esa o'zgarmaydi.

Har bir modul uchun demo `main()`:
```bash
cd backend
python scripts/demo_catalog.py
python scripts/demo_accounts.py
python scripts/demo_purchases.py
```

`demo_purchases.py` natijasi:
```
✔ Ruhlar isyoni: 30,000.00 UZS [card] CARD-1111
✔ Oltin devor: 25,000.00 UZS [wallet] WALLET
✘ Nido: Gift card balance 10,000.00 UZS is less than requested 20,000.00 UZS
Sotib olingan kitoblar: Ruhlar isyoni, Oltin devor
Hamyon qoldig'i: 25,000.00 UZS
```

**Testlar:** `backend/tests/unit/` da 53 ta yangi unit test (jami 56). Ular domen qoidalari, har bir to'lov usuli va servislarni qamraydi.

```bash
pytest -q        # 56 passed
```

BookHub domen modelining UML diagrammasi: [docs/diagrams/domain-model.md](../diagrams/domain-model.md)

## C. Topshiriladigan natija

- Manba kodi: `backend/src/bookhub/domain`, `services`, `infrastructure`, `backend/scripts`
- UML diagrammalar: shu hujjatdagi Transport diagrammasi va [domain-model.md](../diagrams/domain-model.md)
- Sinflar va ularning vazifalari: B bo'limidagi jadvallar
