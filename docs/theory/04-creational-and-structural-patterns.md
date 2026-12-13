# Topshiriq №4: M4 + A4

**M4 (Nazariy):** Loyiha andozalari (Design Patterns) – I: yaratuvchi (Singleton, Factory, Builder) va strukturaviy (Adapter, Decorator, Facade) andozalar.
**A4 (Amaliy):** Singleton, Factory va Builder andozalarini dasturiy loyihada amalga oshirish.

Talaba F.I.Sh.: Saidmurodov Azizbek Guruh: DIM-24

---

## A. Nazariy qism

### 1. Design Pattern va GoF katalogi

**Design pattern** (loyiha andozasi) — dasturlashda tez-tez uchraydigan muammoning sinovdan o'tgan, qayta ishlatiladigan yechim sxemasi. U tayyor kod emas: sinflar va obyektlar qanday tashkil etilishi va o'zaro qanday ishlashi haqidagi shablon. Andozalar jamoaga umumiy til beradi: "bu yerda Decorator" deyish uzoq tushuntirishning o'rnini bosadi.

**GoF katalogi** — Gamma, Helm, Johnson va Vlissides kitobidagi ("Design Patterns", 1994) 23 ta andoza. Ular 3 guruhga bo'linadi:

| Guruh | Savol | Andozalar |
|-------|-------|-----------|
| **Yaratuvchi** (Creational) — 5 ta | Obyekt *qanday yaratiladi*? | Singleton, Factory Method, Abstract Factory, Builder, Prototype |
| **Strukturaviy** (Structural) — 7 ta | Obyektlar *qanday birlashtiriladi*? | Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy |
| **Xulq-atvor** (Behavioral) — 11 ta | Obyektlar *qanday muloqot qiladi*? | Observer, Strategy, Command, State, Template Method, Iterator, Mediator, Memento, Chain of Responsibility, Visitor, Interpreter |

### 2. Singleton: thread-safe variantlar va kamchiliklar

**Maqsad:** sinfning faqat bitta nusxasi bo'lishi va unga global kirish nuqtasi.

**Thread-safe variantlar:**

| Variant | G'oya | Kamchiligi |
|---------|-------|------------|
| Eager initialization | Nusxa modul yuklanganda yaratiladi (Python'da modul darajasidagi obyekt) | Kerak bo'lmasa ham yaratiladi |
| `synchronized` / bitta lock | Har chaqiruvda lock olinadi | Sekin: har murojaat bloklanadi |
| **Double-checked locking** | Avval lock'siz tekshirish, nusxa yo'q bo'lsa lock ichida yana tekshirish | Java'da `volatile` kerak, aks holda chala yaratilgan obyekt ko'rinishi mumkin |
| Initialization-on-demand holder (Java) | Ichki statik sinf: JVM sinfni yuklashni o'zi sinxronlaydi | Faqat JVM'da ishlaydi |
| Enum singleton (Java) | `enum Config { INSTANCE }` | Merosni qo'llab-quvvatlamaydi |
| Metaclass (Python) | `__call__` metaklassda qayta yoziladi + lock | Metaklassni tushunish qiyinroq |

BookHub'da metaklass + double-checked locking ishlatilgan:
```python
class SingletonMeta(type):
    def __call__(cls, *args, **kwargs):
        instance = SingletonMeta._instances.get(cls)
        if instance is None:
            with SingletonMeta._lock:
                instance = SingletonMeta._instances.get(cls)
                if instance is None:
                    instance = super().__call__(*args, **kwargs)
                    SingletonMeta._instances[cls] = instance
        return instance
```

**Kamchiliklari:**
- **Global holat.** Kodning istalgan joyi uni o'zgartira oladi, bog'liqliklar yashirin bo'ladi (bu DIP'ga zid).
- **Testlash qiyinligi.** Testlar orasida holat saqlanib qoladi va testlar bir-biriga ta'sir qiladi. Uni mock bilan almashtirish qiyin. BookHub'da shu sababli `reset_instance()` qo'shilgan, FastAPI'da esa `dependency_overrides` ishlatiladi.
- **SRP buzilishi.** Sinf ham o'z ishini, ham nusxalar sonini boshqaradi.
- **Ko'p oqimli muhitda xavf.** Noto'g'ri yozilsa, ikki nusxa yaratiladi.

### 3. Factory Method va Abstract Factory

| | Factory Method | Abstract Factory |
|--|----------------|------------------|
| Nima yaratadi | **Bitta** mahsulot | O'zaro bog'liq mahsulotlar **oilasi** |
| Mexanizm | Merosxo'r sinf yaratish metodini qayta yozadi | Fabrika obyekti bir nechta yaratish metodiga ega |
| Misol | `Dialog.create_button()` → `WindowsDialog` `WindowsButton` qaytaradi | `GuiFactory` → `create_button()`, `create_checkbox()`; `MacFactory` Mac uslubidagi to'plamni qaytaradi |

```python
class ReportExporter(ABC):
    @abstractmethod
    def create_writer(self) -> Writer: ...

    def export(self, report):
        self.create_writer().write(report)

class PdfReportExporter(ReportExporter):
    def create_writer(self) -> Writer:
        return PdfWriter()
```

```python
class NotificationKit(ABC):
    @abstractmethod
    def create_notifier(self) -> Notifier: ...
    @abstractmethod
    def create_template(self) -> Template: ...

class SmsKit(NotificationKit): ...
class EmailKit(NotificationKit): ...
```

BookHub'dagi `NotificationFactory` — **ro'yxatga oluvchi oddiy fabrika** (registry-based factory). Kanal nomi bo'yicha kerakli `Notifier` yaratiladi. Yangi kanal `register()` orqali qo'shiladi, fabrika kodi o'zgarmaydi (OCP).

### 4. Adapter, Decorator va Facade

| Andoza | Vazifasi | Interfeys | Qo'llanish joyi |
|--------|----------|-----------|-----------------|
| **Adapter** | Mos kelmaydigan interfeysni kutilgan interfeysga o'giradi | **O'zgaradi**: A → B | Tashqi kutubxona yoki eski tizimni ulash, masalan Payme API'ni `PaymentMethod` ga moslash |
| **Decorator** | Obyektga dinamik ravishda yangi xulq qo'shadi | **Bir xil** qoladi | Logging, shifrlash, kesh, retry: `LoggingNotifier(EncryptingNotifier(sms))` |
| **Facade** | Murakkab quyi tizimga soddalashtirilgan yagona kirish beradi | **Yangi, sodda** interfeys | `CheckoutService.checkout()` chegirma, hisob-faktura, to'lov, xarid va xabarni bitta chaqiruvda bajaradi |

- **Decorator va Adapter**: decorator interfeysni saqlab xulq qo'shadi, adapter esa xulqni saqlab interfeysni o'zgartiradi.
- **Facade va Adapter**: facade ko'p obyektni soddalashtiradi, adapter bitta obyektni moslashtiradi.
- **Decorator va meros**: decorator'lar ishlash vaqtida kombinatsiya qilinadi. `LoggingEncryptingSmsNotifier` kabi sinflar portlashi bo'lmaydi.

### 5. Mini-tadqiqot: UML diagrammalar va real qo'llanish

**Singleton**: real holat — `ConfigManager`, logger, connection pool.
```mermaid
classDiagram
    class SingletonMeta {
        -dict _instances
        -Lock _lock
        +__call__() object
        +reset_instance() void
    }
    class ConfigManager {
        -Settings _settings
        +settings Settings
        +reload() Settings
    }
    SingletonMeta <.. ConfigManager : metaclass
```

**Factory**: real holat — bildirishnoma kanalini tanlash, DB drayveri (`create_engine("postgresql://...")`).
```mermaid
classDiagram
    class NotificationFactory {
        -dict _creators
        +register(channel, creator) void
        +create(channel) Notifier
    }
    class Notifier {
        <<interface>>
        +send(notification) void
    }
    Notifier <|.. SmtpEmailNotifier
    Notifier <|.. SmsNotifier
    Notifier <|.. PushNotifier
    NotificationFactory ..> Notifier : creates
```

**Builder**: real holat — murakkab hisobot, HTTP so'rov (`httpx.Request`), SQL so'rov (`select().where().order_by()`).
```mermaid
classDiagram
    class SalesReportBuilder {
        +for_period(start, end) SalesReportBuilder
        +with_purchases(purchases) SalesReportBuilder
        +with_book_titles(titles) SalesReportBuilder
        +top(limit) SalesReportBuilder
        +prepared_by(author) SalesReportBuilder
        +build(generated_at) SalesReport
    }
    class SalesReport {
        +title
        +total_revenue
        +top_books
    }
    SalesReportBuilder ..> SalesReport : builds
```

**Adapter**: real holat — tashqi to'lov tizimi SDK'sini ichki interfeysga moslash.
```mermaid
classDiagram
    class PaymentMethod {
        <<abstract>>
        +pay(amount) PaymentReceipt
    }
    class PaymeClient {
        +create_receipt(sum_tiyin, account) dict
        +pay_receipt(receipt_id, token) dict
    }
    class PaymePaymentAdapter {
        -PaymeClient client
        #_charge(amount) str
    }
    PaymentMethod <|-- PaymePaymentAdapter
    PaymePaymentAdapter --> PaymeClient : adapts
```

**Decorator**: real holat — logging, shifrlash, keshlash, qayta urinish; Python'dagi `@functools.cache`.
```mermaid
classDiagram
    class Notifier {
        <<interface>>
        +send(notification) void
    }
    class NotifierDecorator {
        -Notifier _inner
        +send(notification) void
    }
    Notifier <|.. NotifierDecorator
    NotifierDecorator o-- Notifier : wraps
    NotifierDecorator <|-- LoggingNotifier
    NotifierDecorator <|-- EncryptingNotifier
```

**Facade**: real holat — buyurtma rasmiylashtirish, `requests.get()` (ulanish, sessiya, kodlash yashirin).
```mermaid
classDiagram
    class CheckoutService {
        +checkout(user_id, book_ids, payment_method) CheckoutResult
    }
    CheckoutService --> DiscountCalculator
    CheckoutService --> InvoiceRenderer
    CheckoutService --> PaymentMethod
    CheckoutService --> PurchaseRepository
    CheckoutService --> Notifier
```

---

## B. Amaliy qism

Barcha andozalar `feature/creational-structural-patterns` branch'ida:

```
c8f1df7 feat(core): add thread-safe singleton config manager
4c6cf24 feat(notifications): add notification factory with email, sms and push channels
380d0d6 feat(reports): add fluent sales report builder
50179e2 feat(notifications): add logging and encrypting notifier decorators
01e4aee feat(scripts): add notification and sales report demos
```

### Vazifa 1 (Asosiy): Singleton — thread-safe `ConfigManager`

Fayllar: `backend/src/bookhub/core/singleton.py`, `core/config.py`

- `SingletonMeta`: metaklass, double-checked locking.
- `ConfigManager`: `.env` va environment'dan sozlamalarni bir marta o'qiydi. `get_settings()` endi shu yagona nusxadan foydalanadi.

Test `test_only_one_instance_is_created_under_concurrency`:
- 50 ta oqim `threading.Barrier` yordamida bir vaqtda `ConfigManager()` ni chaqiradi;
- `__init__` ataylab sekinlashtirilgan (10 ms), shunda poyga (race) ehtimoli oshadi;
- natijada `__init__` aynan **1 marta** chaqiriladi va barcha oqimlar bitta obyektni oladi.

### Vazifa 2 (O'rta): Factory — `NotificationFactory`

Fayl: `backend/src/bookhub/infrastructure/notifications/factory.py`

| Kanal | Sinf | Xulqi |
|-------|------|-------|
| `email` | `SmtpEmailNotifier` | SMTP orqali xat |
| `sms` | `SmsNotifier` | 160 belgidan oshsa qisqartiradi |
| `push` | `PushNotifier` | `PushMessage` (app_id, device_token, title, body) |

Yangi tur qo'shish uchun mavjud kod o'zgarmaydi:
```python
factory.register("telegram", lambda: TelegramNotifier(token))
```
Bu `test_new_channel_is_registered_without_changing_factory` testida isbotlangan.

### Vazifa 3 (Murakkab): Builder va Decorator

**Builder** — `backend/src/bookhub/domain/reports/sales.py`:
```python
report = (
    SalesReportBuilder("Oylik savdo hisoboti")
    .for_period(date(2026, 12, 1), date(2026, 12, 31))
    .with_purchases(purchases)
    .with_book_titles(titles)
    .top(3)
    .prepared_by("BookHub admin")
    .build(datetime.now(UTC))
)
```
- Majburiy maydonlar: `title` (konstruktorda), `for_period()`. Ular bo'lmasa `build()` xato beradi.
- Ixtiyoriy maydonlar: xaridlar, kitob nomlari, `top` (standart 10), `prepared_by`.
- Validatsiya: bo'sh sarlavha, teskari davr, `top` 1–50 oralig'idan tashqari → `InvalidReportError`.

**Decorator** — `backend/src/bookhub/infrastructure/notifications/decorators.py`:
- `LoggingNotifier`: yuborishdan oldin va keyin log yozadi. Xatoni log qiladi va qayta ko'taradi.
- `EncryptingNotifier`: xat matnini Fernet (AES-128-CBC + HMAC) bilan shifrlaydi.
- Ular ustma-ust qo'llanadi: `LoggingNotifier(EncryptingNotifier(factory.create("sms"), key))`.

```bash
cd backend
python scripts/demo_notifications.py
python scripts/demo_sales_report.py
pytest -q        # 102 passed
```

`demo_sales_report.py` natijasi:
```
Oylik savdo hisoboti (2026-12-01 — 2026-12-12)
Xaridlar: 6, mijozlar: 3
Tushum: 140,000.00 UZS
  1. Nido: 3 nusxa, 60,000.00 UZS
  2. Oltin devor: 2 nusxa, 50,000.00 UZS
  3. Ruhlar isyoni: 1 nusxa, 30,000.00 UZS
```

**Unit testlar** (23 ta yangi):
- `tests/unit/core/test_config_manager.py`
- `tests/unit/infrastructure/test_notification_factory.py`
- `tests/unit/infrastructure/test_notifier_decorators.py`
- `tests/unit/domain/test_sales_report_builder.py`

## C. Topshiriladigan natija

- Ishlaydigan loyiha: Singleton, Factory, Builder va Decorator andozalari
- UML diagrammalar: A.5 bo'limi
- Har bir andoza uchun unit testlar: B bo'limi
