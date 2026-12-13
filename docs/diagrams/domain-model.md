# BookHub domen modeli

```mermaid
classDiagram
    direction LR

    class Entity {
        <<abstract>>
        +UUID id
        +__eq__(other) bool
        +__hash__() int
    }

    class Money {
        <<value object>>
        +Decimal amount
        +str currency
        +is_zero bool
        +__add__(other) Money
        +__sub__(other) Money
    }

    class Author {
        +str full_name
    }

    class Genre {
        +str name
    }

    class Book {
        +str title
        +Money price
        +list~Author~ authors
        +list~Genre~ genres
        -dict _editions
        +is_free bool
        +add_edition(edition) void
        +change_price(price) void
    }

    class BookEdition {
        <<abstract>>
        +format EditionFormat
        +estimated_completion_time()* timedelta
        +file_size_mb()* Decimal
        +summary() str
    }

    class PdfEdition {
        -int _page_count
    }
    class EpubEdition {
        -int _word_count
    }
    class AudioEdition {
        -timedelta _duration
        -int _bitrate_kbps
    }

    class User {
        +str email
        +str full_name
        +Role role
        +Wallet wallet
        +is_admin bool
    }

    class Wallet {
        -Money _balance
        +top_up(amount) void
        +withdraw(amount) void
    }

    class PaymentMethod {
        <<abstract>>
        +method_type PaymentMethodType
        +pay(amount) PaymentReceipt
        #_charge(amount)* str
    }

    class CardPayment
    class WalletPayment
    class GiftCardPayment

    class PaymentReceipt {
        <<value object>>
        +PaymentMethodType method
        +Money amount
        +str reference
        +datetime paid_at
    }

    class Purchase {
        +UUID user_id
        +UUID book_id
        +Money price
        +PaymentReceipt receipt
    }

    class BookRepository {
        <<interface>>
    }
    class UserRepository {
        <<interface>>
    }
    class PurchaseRepository {
        <<interface>>
    }

    class PurchaseService {
        +purchase_book(user_id, book_id, payment_method) Purchase
        +has_access(user_id, book_id) bool
        +list_owned_books(user_id) list~Book~
    }

    Entity <|-- Author
    Entity <|-- Genre
    Entity <|-- Book
    Entity <|-- User
    Entity <|-- Purchase

    Book o-- Author
    Book o-- Genre
    Book *-- BookEdition
    BookEdition <|-- PdfEdition
    BookEdition <|-- EpubEdition
    BookEdition <|-- AudioEdition

    User *-- Wallet
    PaymentMethod <|-- CardPayment
    PaymentMethod <|-- WalletPayment
    PaymentMethod <|-- GiftCardPayment
    WalletPayment --> Wallet
    PaymentMethod ..> PaymentReceipt : creates
    Purchase *-- PaymentReceipt

    PurchaseService --> BookRepository
    PurchaseService --> UserRepository
    PurchaseService --> PurchaseRepository
    PurchaseService ..> PaymentMethod : uses
```
