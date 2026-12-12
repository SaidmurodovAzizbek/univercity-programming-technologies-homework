# Topshiriq №3: M3 + A3

**M3 (Nazariy):** SOLID tamoyillari va "Clean Code" (toza kod) konsepsiyasi. Kodni refaktoring qilish usullari.
**A3 (Amaliy):** SOLID tamoyillarini mavjud kod bazasiga tatbiq etish va refaktoring qilish.

Talaba F.I.Sh.: Saidmurodov Azizbek Guruh: DIM-24

---

## A. Nazariy qism

### 1. SOLID tamoyillari

**S — Single Responsibility Principle.** Sinfning o'zgarishi uchun faqat bitta sabab bo'lishi kerak.

```python
class Invoice: ...                  # hisob-faktura ma'lumoti va summalar
class PlainTextInvoiceRenderer: ... # faqat matn ko'rinishi
class SmtpEmailNotifier: ...        # faqat email yuborish
```
Email serveri yoki hisob-faktura shakli o'zgarsa, faqat bitta sinf o'zgaradi.

**O — Open/Closed Principle.** Kod kengaytirish uchun ochiq, o'zgartirish uchun yopiq.

```python
class DiscountPolicy(ABC):
    def is_applicable(self, context: DiscountContext) -> bool: ...
    def calculate(self, context: DiscountContext) -> Money: ...

class WeekendDiscount(DiscountPolicy): ...  # yangi chegirma, DiscountCalculator o'zgarmaydi
```

**L — Liskov Substitution Principle.** Merosxo'r ota sinf o'rnida ishlatilganda dastur to'g'ri ishlashda davom etishi kerak.

```python
def checkout(..., payment_method: PaymentMethod) -> CheckoutResult:
    receipt = payment_method.pay(invoice.total)
```
`CardPayment`, `WalletPayment`, `GiftCardPayment` har biri bir xil shartnomani bajaradi: summani qabul qiladi va `PaymentReceipt` qaytaradi, xato bo'lsa `PaymentError` chiqaradi. Klassik buzilish misoli: `Square(Rectangle)`. Kvadratda `set_width()` balandlikni ham o'zgartiradi, bu `Rectangle` dan kutilgan xulqni buzadi.

**I — Interface Segregation Principle.** Mijozni ishlatmaydigan metodlarga bog'lamaslik kerak.

```python
class Notifier(Protocol):
    def send(self, notification: Notification) -> None: ...
```
`CheckoutService` ga `send_email`, `send_sms`, `send_push`, `schedule` metodlari bor "semiz" interfeys emas, faqat `send()` kerak.

**D — Dependency Inversion Principle.** Yuqori darajadagi modul past darajadagi modulga emas, abstraksiyaga bog'lanadi.

```python
class CheckoutService:
    def __init__(self, books: BookRepository, ..., notifier: Notifier) -> None: ...
```
`CheckoutService` `InMemoryBookRepository` yoki `smtplib` haqida bilmaydi. Konkret sinflar tashqaridan beriladi (Dependency Injection).

### 2. Code smell

**Code smell** — kod xato emas, lekin dizayndagi muammoga ishora qiluvchi belgi. U kodni o'qish, o'zgartirish va testlashni qiyinlashtiradi.

| Smell | Ta'rif | Belgisi |
|-------|--------|---------|
| **Long Method** | Juda uzun metod, bir nechta ish bajaradi | Ichida bo'limlar bor, ularni "endi esa…" deb tushuntirish kerak |
| **God Class** | Hamma narsani biladigan va qiladigan sinf | Ko'p maydon, ko'p import, nomi `Manager`/`Helper` |
| **Duplicate Code** | Bir xil mantiq bir necha joyda | Bitta qoida o'zgarsa, bir nechta faylni tuzatish kerak |
| **Long Parameter List** | Funksiya 4–5 tadan ortiq parametr oladi | Parametrlar birga yuradi, ularni obyektga birlashtirish mumkin |
| **Switch/If Statements** | Tur bo'yicha `if/elif` zanjiri | Yangi tur qo'shilganda zanjir uzayadi |
| **Primitive Obsession** | Domen tushunchalari uchun oddiy tiplar | Pul `float` da, to'lov turi `str` da |
| **Flag Argument** | `bool` parametr funksiya xulqini o'zgartiradi | `checkout(..., send_email=False)` |
| **Feature Envy** | Metod boshqa obyekt ma'lumotlari bilan ko'proq ishlaydi | `obj.a.b.c` zanjirlari |
| **Magic Numbers/Strings** | Izohsiz konstantalar | `if promo_code == "READER20"`, `* Decimal("0.15")` |

### 3. Toza kod qoidalari

**Nomlash:**
- Nom maqsadni ochib bersin: `days_since_purchase` deb yozing, `d` emas.
- Sinf ot bilan nomlanadi (`Invoice`, `DiscountCalculator`), metod fe'l bilan (`calculate`, `send`).
- Bool qiymatlar savol shaklida: `is_free`, `has_access`, `is_applicable`.
- Qisqartma va kodlashdan qoching: `usr_mgr`, `strName` yozmang.
- Bitta tushuncha uchun bitta so'z ishlating: hamma joyda `get`, aralash `fetch`/`retrieve` emas.

**Funksiya hajmi:**
- Funksiya kichik bo'lsin (odatda 20 qatorgacha) va **bitta ish** bajarsin.
- Bitta abstraksiya darajasi: `checkout()` qadamlarni chaqiradi, tafsilotlar yordamchi metodlarda.
- Parametrlar 0–3 ta. Ko'p bo'lsa, ularni obyektga birlashtiring (`DiscountContext`).
- Flag argumentdan qoching, yon ta'sirlarni yashirmang.
- Command–Query Separation: metod yoki holatni o'zgartiradi, yoki qiymat qaytaradi.

**Izohlash:**
- Yaxshi kodga izoh kerak emas. Izoh o'rniga aniq nom yoki alohida funksiya yozing.
- Eskirgan, yolg'on yoki kodni takrorlovchi izohlar zarar keltiradi.
- O'chirilgan kodni izoh ichida saqlamang: bunga Git bor.
- Faqat "nima uchun" degan savolga javob beruvchi izoh oqlanadi: biznes qaror yoki tashqi cheklov.

### 4. Asosiy refaktoring usullari

| Usul | Qachon qo'llanadi | BookHub'da |
|------|-------------------|------------|
| **Extract Method** | Uzun metod ichida mustaqil qism bor | `checkout()` → `_collect_purchasable_books()`, `_calculate_discount()`, `_record_purchases()`, `_send_invoice()` |
| **Extract Class** | Sinf bir nechta mas'uliyatni bajaradi | `CheckoutManager` → `Invoice`, `PlainTextInvoiceRenderer`, `SmtpEmailNotifier`, `DiscountCalculator` |
| **Rename** | Nom maqsadni ochib bermaydi | `CheckoutManager` → `CheckoutService` |
| **Move Method** | Metod boshqa sinf ma'lumotlari bilan ko'proq ishlaydi | Xarid shartlari tekshiruvi → `domain/purchases/eligibility.py` (ikki servisdagi takror kod olib tashlandi) |
| **Replace Conditional with Polymorphism** | Tur bo'yicha `if/elif` zanjiri | Chegirmalar → `DiscountPolicy`. To'lov turi `str` → `PaymentMethod` obyekti |
| **Introduce Parameter Object** | Birga yuruvchi parametrlar | `DiscountContext(subtotal, item_count, previous_purchase_count, promo_code)` |
| **Remove Flag Argument** | `bool` xulqni o'zgartiradi | `send_email: bool` → `Notifier` abstraksiyasi (testda `InMemoryNotifier`) |

Xavfsiz refaktoring tartibi:
1. Kod xulqini **testlar** bilan mahkamlash (characterization tests).
2. Kichik qadamlar bilan o'zgartirish.
3. Har qadamdan keyin testlarni ishga tushirish va commit qilish.

### 5. Mini-tadqiqot: SOLID buzilgan 5 ta joy

Tahlil qilingan kod: `CheckoutManager` refaktoringdan oldingi holatda, commit `b3fc0b3`.

```python
class CheckoutManager:
    def __init__(self, books: InMemoryBookRepository, users: InMemoryUserRepository,
                 purchases: InMemoryPurchaseRepository,
                 smtp_host: str = "localhost", smtp_port: int = 25) -> None: ...

    def checkout(self, user_id, book_ids, payment_type: str, payment_details: dict[str, str],
                 promo_code: str | None = None, send_email: bool = True) -> str:
        ...
        if promo_code == "BOOKHUB10":
            discount = subtotal * Decimal("0.10")
        elif promo_code == "READER20":
            ...
        elif len(books) >= 3:
            ...
        if payment_type == "card":
            method = CardPayment(payment_details["number"], ...)
        elif payment_type == "wallet":
            ...
        lines = [f"Invoice {invoice_number}", ...]
        if send_email:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as smtp:
                smtp.send_message(message)
        return invoice_text
```

| № | Joy | Buzilgan tamoyil | Sabab |
|---|-----|------------------|-------|
| 1 | `checkout()`: tekshiruv, chegirma, to'lov, hisob-faktura matni, email (100 qatorga yaqin) | **SRP** | O'zgarish uchun 5 ta sabab bor: chegirma qoidasi, to'lov turi, hisob-faktura shakli, email serveri, xarid qoidasi. Har biri bitta sinfni o'zgartiradi |
| 2 | `if promo_code == ... elif len(books) >= 3 ...` | **OCP** | Yangi chegirma qo'shish uchun mavjud metodni tahrirlash kerak. Bu ishlayotgan kodni buzish xavfini tug'diradi |
| 3 | `if payment_type == "card" ... elif "wallet" ...` | **OCP**, **LSP** | Polimorfizm o'rniga string bo'yicha tarmoqlanish. `PaymentMethod` ierarxiyasi bor, lekin ishlatilmaydi. Yangi to'lov usuli `CheckoutManager` ni o'zgartirishni talab qiladi |
| 4 | Konstruktor `InMemoryBookRepository` va boshqa konkret sinflarni oladi, `smtplib.SMTP` metod ichida yaratiladi | **DIP** | Yuqori darajadagi biznes jarayon past darajadagi tafsilotlarga (xotira, SMTP protokoli) bog'langan. Uni PostgreSQL'ga o'tkazib yoki SMTP'siz testlab bo'lmaydi |
| 5 | `payment_details: dict[str, str]` + `send_email: bool` | **ISP** | Chaqiruvchi o'zi ishlatmaydigan parametrlarga bog'langan: hamyon bilan to'lovda ham karta lug'ati beriladi. Testlar SMTP'dan qochish uchun `send_email=False` yozishga majbur |

---

## B. Amaliy qism

Barcha o'zgarishlar `feature/checkout-refactoring` branch'ida, har biri alohida commit:

```
b3fc0b3 feat(checkout): add checkout manager with discounts, invoice and email
4f37396 test(checkout): add characterization tests for checkout manager
1467ee1 refactor(purchases): extract purchase eligibility rules into domain function
5774584 refactor(pricing): replace discount conditionals with discount policies
3707fb4 refactor(invoices): extract invoice model and plain text renderer
2a77fb5 refactor(notifications): send invoices through notifier abstraction
d24d31f refactor(checkout): replace checkout manager with dependency-injected checkout service
312aa63 test(domain): cover discount policies and invoices
a6de1ad feat(scripts): add checkout demo script
```

Birinchi ikki commit bilan "god class" va uning hozirgi xulqini mahkamlovchi 6 ta xarakterizatsiya testi yozilgan. Keyingi har bir refaktoring commit'idan keyin shu testlar o'zgarishsiz o'tgan. Faqat 6-commit'da `send_email=False` flag'i olib tashlanganda, ular yangi API'ga moslashtirilgan.

### Vazifa 1 (Asosiy): god class'ni SRP bo'yicha ajratish

| Oldin: `CheckoutManager` ichida | Keyin: alohida sinf yoki modul |
|---------------------------------|--------------------------------|
| Foydalanuvchi va kitoblarni tekshirish | `CheckoutService._collect_purchasable_books()` + `ensure_book_is_purchasable()` |
| Chegirma hisoblash | `domain/pricing/discounts.py`: `DiscountCalculator`, `DiscountPolicy` |
| To'lov turini tanlash | Chaqiruvchi tayyor `PaymentMethod` beradi |
| Hisob-faktura summalari | `domain/invoices/models.py`: `Invoice`, `InvoiceLine` |
| Hisob-faktura matni | `infrastructure/invoices/plain_text.py`: `PlainTextInvoiceRenderer` |
| Email yuborish | `infrastructure/notifications/smtp.py`: `SmtpEmailNotifier` |

### Vazifa 2 (O'rta): chegirmalar OCP asosida

**Oldin:**
```python
if promo_code == "BOOKHUB10":
    discount = subtotal * Decimal("0.10")
    discount_name = "Promo code BOOKHUB10"
elif promo_code == "READER20":
    discount = subtotal * Decimal("0.20")
    discount_name = "Promo code READER20"
elif len(books) >= 3:
    discount = subtotal * Decimal("0.15")
    discount_name = "Bulk purchase"
elif not self.purchases.list_by_user(user_id):
    discount = subtotal * Decimal("0.05")
    discount_name = "First purchase"
```

**Keyin:**
```python
class DiscountCalculator:
    def __init__(self, policies: Sequence[DiscountPolicy]) -> None:
        self._policies = tuple(policies)

    def calculate(self, context: DiscountContext) -> AppliedDiscount | None:
        policy = next((p for p in self._policies if p.is_applicable(context)), None)
        return policy.apply(context) if policy else None
```

Siyosatlar `PromoCodeDiscount`, `BulkPurchaseDiscount`, `FirstPurchaseDiscount` ro'yxat ko'rinishida beriladi, ustuvorlik ro'yxat tartibi bilan belgilanadi.

Yangi chegirma qo'shish uchun mavjud kod o'zgarmaydi: yangi sinf yoziladi va ro'yxatga qo'shiladi. Bu `test_new_policy_is_added_without_changing_calculator` testida isbotlangan (`WeekendDiscount`).

### Vazifa 3 (Murakkab): DIP va ISP

**Oldin:**
```python
def __init__(self, books: InMemoryBookRepository, users: InMemoryUserRepository,
             purchases: InMemoryPurchaseRepository, smtp_host="localhost", smtp_port=25): ...
```

**Keyin:**
```python
class CheckoutService:
    def __init__(
        self,
        books: BookRepository,
        users: UserRepository,
        purchases: PurchaseRepository,
        discounts: DiscountCalculator,
        invoice_renderer: InvoiceRenderer,
        notifier: Notifier,
    ) -> None: ...

    def checkout(self, user_id, book_ids, payment_method: PaymentMethod, promo_code=None):
        user = self._get_user(user_id)
        books = self._collect_purchasable_books(user_id, book_ids)
        invoice = Invoice.issue(user, books, self._calculate_discount(user_id, books, promo_code))

        receipt = payment_method.pay(invoice.total)
        purchases = self._record_purchases(user_id, books, receipt)
        self._send_invoice(user, invoice)
        return CheckoutResult(invoice=invoice, receipt=receipt, purchases=purchases)
```

- **DIP.** Barcha bog'liqliklar `Protocol` yoki abstrakt sinf. Konkret sinflar faqat "kompozitsiya ildizida" yig'iladi (`scripts/demo_checkout.py`, testlar). Testda `InMemoryNotifier`, demoda `ConsoleNotifier`, production'da `SmtpEmailNotifier` ishlatiladi, servis kodi esa bir xil.
- **ISP.** `Notifier` va `InvoiceRenderer` bittadan metodga ega. `payment_details: dict` va `send_email: bool` olib tashlangan.

### Before/after taqqoslash

| Ko'rsatkich | Oldin | Keyin |
|-------------|-------|-------|
| `checkout()` uzunligi | ~85 qator | 10 qator + 5 ta kichik yordamchi metod |
| Konkret sinflarga bog'liqlik | 3 ta in-memory repozitoriy + `smtplib` | 0 ta |
| Yangi chegirma qo'shish | `checkout()` ni tahrirlash | Yangi `DiscountPolicy` sinfi |
| Yangi to'lov usuli | `checkout()` ni tahrirlash | Yangi `PaymentMethod` sinfi |
| Testlash | SMTP'dan qochish uchun `send_email=False` | `InMemoryNotifier` bilan yuborilgan xatni tekshirish |
| Natija turi | `str` (faqat matn) | `CheckoutResult` (invoice, receipt, purchases) |
| Takror kod | Xarid shartlari ikki servisda | Bitta `ensure_book_is_purchasable()` |
| Testlar soni | 63 | 79 |

Refaktoring paytida ikkita xato ham tuzatildi:
- bo'sh savat endi `EmptyCartError` beradi (oldin noaniq to'lov xatosi chiqardi);
- savatdagi bir xil kitob endi ikki marta hisoblanmaydi.

```bash
cd backend
pytest -q                          # 79 passed
python scripts/demo_checkout.py
```

## C. Topshiriladigan natija

- Refaktoring qilingan kod: `backend/src/bookhub/services/checkout_service.py`, `domain/pricing`, `domain/invoices`, `domain/notifications`, `infrastructure/invoices`, `infrastructure/notifications`
- Before/after hisobot: B bo'limi va `git log feature/checkout-refactoring`
- Har bir SOLID tamoyili bo'yicha izoh: A.1 va B bo'limlari
