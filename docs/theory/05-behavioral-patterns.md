# Topshiriq №5: M5 + A5

**M5 (Nazariy):** Loyiha andozalari – II: xulq-atvor (Observer, Strategy, Command) andozalari va ularning amaliy qo'llanilishi.
**A5 (Amaliy):** Observer va Strategy andozalari yordamida hodisalarni boshqaruvchi modul ishlab chiqish.

Talaba F.I.Sh.: Saidmurodov Azizbek Guruh: DIM-24

---

## A. Nazariy qism

### 1. Observer: push va pull modellari

**Observer** — bitta obyekt (Subject) holati o'zgarganda unga obuna bo'lgan barcha obyektlar (Observer) avtomatik xabardor qilinadi. Subject obunachilarni tanimaydi, faqat ularning umumiy interfeysini biladi.

| | Push modeli | Pull modeli |
|--|-------------|-------------|
| Nima uzatiladi | Subject o'zgargan ma'lumotni xabar ichida **o'zi yuboradi** | Subject faqat "o'zgardi" deydi, observer kerakli ma'lumotni **o'zi so'raydi** |
| Chaqiruv | `observer.update(temperature=25, humidity=60)` | `observer.update(subject)` → `subject.get_temperature()` |
| Afzallik | Observer Subject'ni bilmaydi, bog'liqlik kuchsiz | Observer faqat kerakli narsani oladi |
| Kamchilik | Keraksiz ma'lumot ham yuboriladi, xabar formati qat'iy | Observer Subject'ga bog'lanadi, qo'shimcha so'rovlar bo'ladi |

BookHub'da **push** modeli ishlatilgan: `BookPurchased` hodisasi kerakli hamma ma'lumotni (user_id, book_id, title, price) o'zi olib keladi.

Qayerlarda ishlatiladi:
- **Brauzer**: `addEventListener`.
- **Java**: `PropertyChangeListener`, Spring `ApplicationEventPublisher`.
- **.NET**: `event`/`delegate`, `IObservable<T>`.
- **Python**: Django signals (`post_save`), Qt signals/slots.
- **Reaktiv kutubxonalar**: RxJS, RxJava.
- **UI freymvorklar**: React state, Vue reactivity.

### 2. Strategy va State

**O'xshashligi.** Ikkalasida ham kontekst obyekt xulqni alohida obyektga topshiradi (kompozitsiya + polimorfizm). UML diagrammalari deyarli bir xil.

| | Strategy | State |
|--|----------|-------|
| Maqsad | Bir vazifaning **almashtiriladigan algoritmlari** | Obyekt **holatiga qarab** xulqning o'zgarishi |
| Kim almashtiradi | Mijoz (tashqaridan): `pricer.change_plan(SEVEN_DAY_RENTAL)` | Holatlarning o'zi: `state.next()` keyingi holatni o'rnatadi |
| Bir-birini biladimi | Strategiyalar bir-birini bilmaydi | Holatlar odatda bir-biriga o'tishni biladi |
| Misol | Saralash algoritmi, narxlash, siqish formati | Buyurtma: `New → Paid → Delivered → Closed`; TCP ulanish holatlari |

### 3. Command orqali Undo/Redo

**Command** so'rovni obyektga aylantiradi: `execute()` va `undo()` metodlari bor. Bu so'rovlarni saqlash, navbatga qo'yish, log qilish va bekor qilish imkonini beradi.

Undo/Redo mexanizmi:
1. Har bir amal `Command` obyekti sifatida yaratiladi va `undo()` uchun kerakli ma'lumotni saqlaydi. Masalan, `DeleteTextCommand` o'chirilgan matnni eslab qoladi.
2. `CommandHistory.execute(cmd)`: `cmd.execute()` chaqiriladi, buyruq **undo stack**'ga qo'shiladi, **redo stack** tozalanadi.
3. `undo()`: undo stack'dan oxirgi buyruq olinadi, `cmd.undo()` chaqiriladi, buyruq redo stack'ga o'tadi.
4. `redo()`: redo stack'dan olinadi, `cmd.execute()` chaqiriladi, buyruq undo stack'ga qaytadi.
5. Xotira cheklovi: tarix uzunligi chegaralanadi (`limit`), eng eski buyruqlar tashlanadi.

```python
class DeleteTextCommand(EditCommand):
    def execute(self) -> None:
        self._removed = self._note.delete(self._position, self._length)

    def undo(self) -> None:
        self._note.insert(self._position, self._removed)
```

Murakkab buyruq (macro) bir nechta buyruqdan tuziladi. `ReplaceTextCommand` = Delete + Insert, undo esa teskari tartibda bajariladi.

### 4. Xulq-atvor andozalarining event-driven arxitekturadagi o'rni

Event-driven arxitektura (EDA) tizim qismlarining hodisalar orqali muloqot qilishiga asoslanadi.

- **Observer → Publish/Subscribe.** EDA'ning yuragi. Hodisa ishlab chiqaruvchi (producer) iste'molchilarni (consumer) bilmaydi. Jarayon ichida bu `EventBus`, tizimlar orasida esa broker: RabbitMQ, Kafka.
- **Command → xabar.** Navbatga qo'yiladigan "buni bajar" so'rovi (`SendInvoiceEmail`). Uni boshqa jarayon yoki keyinroq bajarish, qayta urinish va log qilish mumkin. CQRS'dagi "command" ham shu g'oya.
- **Strategy → handler tanlash.** Hodisa turi yoki konfiguratsiyaga qarab qayta ishlash algoritmi almashtiriladi: retry siyosati, serializatsiya formati, narxlash.
- **Mediator.** Komponentlar bir-biri bilan to'g'ridan-to'g'ri emas, markaziy vositachi orqali gaplashadi (EventBus ham mediatorning bir ko'rinishi).
- **Chain of Responsibility.** Middleware zanjirlari.

Natijada komponentlar **kuchsiz bog'langan**:
- `CheckoutService` email, statistika yoki audit haqida bilmaydi, faqat hodisa e'lon qiladi;
- yangi reaksiya qo'shish uchun yangi obunachi yoziladi, servis o'zgarmaydi (OCP).

### 5. Mini-tadqiqot: sequence diagrammalar va real misollar

**Observer** — xariddan keyin hodisalarni tarqatish:
```mermaid
sequenceDiagram
    participant C as CheckoutService
    participant B as EventBus
    participant S as SalesStatistics
    participant A as AuditTrail
    participant I as InvoiceEmailSubscriber
    participant N as Notifier
    C->>B: publish(BookPurchased)
    B->>S: __call__(event)
    B->>A: __call__(event)
    C->>B: publish(CheckoutCompleted)
    B->>I: __call__(event)
    I->>N: send(Notification)
    B->>A: __call__(event)
```
Real misollar:
1. YouTube kanaliga obuna: yangi video chiqqanda barcha obunachilar xabar oladi.
2. Birja: aksiya narxi o'zgarganda treyder terminallari va grafiklar yangilanadi.

**Strategy** — kirish turini runtime'da almashtirish:
```mermaid
sequenceDiagram
    participant U as Mijoz kodi
    participant P as AccessPricer
    participant S1 as PermanentAccess
    participant S2 as RentalAccess(7)
    U->>P: quote(book, now)
    P->>S1: price_for(price)
    S1-->>P: 20 000
    U->>P: change_plan(SEVEN_DAY_RENTAL)
    U->>P: quote(book, now)
    P->>S2: price_for(price)
    S2-->>P: 6 000
    P->>S2: expires_at(now)
    S2-->>P: now + 7 kun
```
Real misollar:
1. Navigator: eng tez, eng qisqa yoki pullik yo'lsiz marshrut.
2. Taksi narxi: oddiy, "pik soat" va tungi tarif.

**Command** — qaydni tahrirlash va bekor qilish:
```mermaid
sequenceDiagram
    participant U as Foydalanuvchi
    participant H as CommandHistory
    participant D as DeleteTextCommand
    participant N as ReadingNote
    U->>H: execute(DeleteTextCommand)
    H->>D: execute()
    D->>N: delete(pos, len)
    N-->>D: removed text
    U->>H: undo()
    H->>D: undo()
    D->>N: insert(pos, removed)
    U->>H: redo()
    H->>D: execute()
```
Real misollar:
1. Matn muharriri (Word, VS Code): Ctrl+Z / Ctrl+Y.
2. Restoran: ofitsiant buyurtmani (command) yozib oshxonaga beradi. Buyurtma navbatda turadi va bekor qilinishi mumkin.

---

## B. Amaliy qism

Barcha o'zgarishlar `feature/behavioral-patterns` branch'ida:

```
89205d1 feat(events): add domain events and observer-based event bus
bccd5b6 feat(events): add invoice email, sales statistics and audit subscribers
bbcc23b refactor(checkout): publish domain events instead of sending invoices directly
166633f feat(pricing): add permanent and rental access plan strategies
8a1806c feat(checkout): let customers choose access plan at checkout
3559913 feat(notes): add reading note commands with undo and redo history
5b918b4 feat(scripts): add reading notes undo and redo demo
```

Topshiriqdagi misollar BookHub domeniga moslashtirilgan:

| Topshiriqda | BookHub'da |
|-------------|------------|
| `WeatherStation` (Subject) | `EventBus` + `CheckoutService` (hodisa manbai) |
| `PhoneDisplay`, `WebDisplay`, `LoggerObserver` | `InvoiceEmailSubscriber`, `SalesStatistics`, `AuditTrail` |
| Yetkazish narxi: Standart / Ekspress / Xalqaro | Kirish narxi: doimiy xarid / 7 kunlik ijara / 30 kunlik ijara |
| Matn muharririda Undo/Redo | O'quvchi qaydlari (`ReadingNote`) uchun Undo/Redo |

### Vazifa 1 (Asosiy): Observer

Fayllar: `domain/events/models.py`, `domain/events/bus.py`, `services/subscribers/`

- `EventBus.subscribe(event_type, handler)` `Subscription` qaytaradi. `subscription.cancel()` obunani bekor qiladi.
- `publish()` hodisani o'z turidagi va ota turidagi obunachilarga yetkazadi: `DomainEvent` ga obuna bo'lgan `AuditTrail` barcha hodisalarni oladi.
- `CheckoutService` endi email yubormaydi: u `BookPurchased` va `CheckoutCompleted` hodisalarini e'lon qiladi, email esa `InvoiceEmailSubscriber` vazifasi.

### Vazifa 2 (O'rta): Strategy

Fayl: `domain/pricing/access.py`

| Strategiya | Narx | Muddat |
|------------|------|--------|
| `PermanentAccess` | 100% | Cheksiz |
| `SEVEN_DAY_RENTAL` | 30% | 7 kun |
| `THIRTY_DAY_RENTAL` | 50% | 30 kun |

- `AccessPricer` (kontekst) strategiyani runtime'da `change_plan()` bilan almashtiradi.
- `CheckoutService.checkout(..., access_plan=SEVEN_DAY_RENTAL)` ijara qiladi:
  - `Purchase.expires_at` belgilanadi;
  - `has_active_access()` muddati o'tgan ijarani hisobga olmaydi, shuning uchun kitobni qayta ijaraga yoki sotib olish mumkin.

### Vazifa 3 (Murakkab): EventBus (Observer + Strategy) va Command

- **EventBus**: kitob sotib olinganda hodisalar obunachilarga tarqaladi. Narx esa tanlangan kirish strategiyasi bo'yicha hisoblanadi: ikki andoza bitta jarayonda ishlaydi.
- **Command**: `domain/notes/commands.py`. `InsertTextCommand`, `DeleteTextCommand`, `ReplaceTextCommand` va undo/redo stack'li `CommandHistory`.

`demo_reading_notes.py` natijasi:
```
Yozish        | Otabek Marg'ilonga keldi.
Qo'shish      | Otabek Marg'ilonga keldi. Kumush bilan tanishdi.
Almashtirish  | Yosh savdogar Marg'ilonga keldi. Kumush bilan tanishdi.
O'chirish     | Yosh savdogar Marg'ilonga keldi.
Undo          | Yosh savdogar Marg'ilonga keldi. Kumush bilan tanishdi.
Undo          | Otabek Marg'ilonga keldi. Kumush bilan tanishdi.
Redo          | Yosh savdogar Marg'ilonga keldi. Kumush bilan tanishdi.
```

**Demo stsenariylar va testlar:**
```bash
cd backend
python scripts/demo_checkout.py        # hodisalar, statistika, audit
python scripts/demo_reading_notes.py   # undo/redo
pytest -q                              # 127 passed
```

Yangi unit testlar (25 ta):
- `test_event_bus.py`
- `test_subscribers.py`
- `test_access_plans.py`
- `test_note_commands.py`
- `test_checkout_service.py` dagi hodisa va ijara testlari

## C. Topshiriladigan natija

- Hodisalarni boshqaruvchi modul kodi: `domain/events`, `services/subscribers`
- Demo stsenariylar: `scripts/demo_checkout.py`, `scripts/demo_reading_notes.py`
- Unit testlar: 25 ta (talab: kamida 5 ta)
