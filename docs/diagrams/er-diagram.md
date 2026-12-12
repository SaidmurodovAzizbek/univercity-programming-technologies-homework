# BookHub ER diagrammasi

Alembic `0003` migratsiyasidan keyingi sxema.

```mermaid
erDiagram
    USERS ||--o{ ORDERS : "beradi"
    ORDERS ||--|{ ORDER_ITEMS : "tarkibida"
    BOOKS ||--o{ ORDER_ITEMS : "sotiladi"
    BOOKS ||--o{ BOOK_EDITIONS : "formatlari"
    BOOKS ||--o{ BOOK_AUTHORS : ""
    AUTHORS ||--o{ BOOK_AUTHORS : ""
    BOOKS ||--o{ BOOK_GENRES : ""
    GENRES ||--o{ BOOK_GENRES : ""

    USERS {
        uuid id PK
        varchar email UK
        varchar full_name
        varchar role
        bigint wallet_balance_minor
        char currency
    }
    AUTHORS {
        uuid id PK
        varchar full_name
    }
    GENRES {
        uuid id PK
        varchar name UK
    }
    BOOKS {
        uuid id PK
        varchar title "ix_books_title"
        varchar isbn UK "0002 migratsiya"
        text description
        int published_year
        bigint price_minor
        char currency
    }
    BOOK_AUTHORS {
        uuid book_id PK, FK
        uuid author_id PK, FK
    }
    BOOK_GENRES {
        uuid book_id PK, FK
        uuid genre_id PK, FK
    }
    BOOK_EDITIONS {
        int id PK
        uuid book_id FK
        varchar format "book_id bilan UK"
        int page_count
        int word_count
        int duration_seconds
        int bitrate_kbps
    }
    ORDERS {
        uuid id PK "to'lov tranzaksiyasi"
        uuid user_id FK
        varchar payment_method
        varchar reference
        bigint amount_minor
        char currency
        timestamptz paid_at
    }
    ORDER_ITEMS {
        uuid id PK
        uuid order_id FK
        uuid book_id FK "ix_order_items_book_id"
        bigint price_minor
        char currency
        timestamptz expires_at "ijara muddati"
    }
```

| Bog'lanish | Turi | ORM'da |
|------------|------|--------|
| Kitob – Muallif | M:N | `relationship(secondary=book_authors)` |
| Kitob – Janr | M:N | `relationship(secondary=book_genres)` |
| Kitob – Nashr formati | 1:N | `relationship(back_populates="book", cascade="all, delete-orphan")` |
| Foydalanuvchi – Buyurtma | 1:N | `orders.user_id` FK, `ondelete="RESTRICT"` |
| Buyurtma – Element | 1:N | `relationship(back_populates="order", cascade="all, delete-orphan")` |
| Kitob – Element | 1:N | `order_items.book_id` FK |

Pul summalari `bigint` turida eng kichik birlikda (tiyin) saqlanadi. Shu sababli suzuvchi nuqta xatolari bo'lmaydi.
