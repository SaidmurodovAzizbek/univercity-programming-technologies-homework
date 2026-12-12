from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index("ix_books_title", "books", ["title"])
    op.create_index("ix_order_items_book_id", "order_items", ["book_id"])
    op.create_index("ix_orders_user_id_paid_at", "orders", ["user_id", "paid_at"])


def downgrade() -> None:
    op.drop_index("ix_orders_user_id_paid_at", table_name="orders")
    op.drop_index("ix_order_items_book_id", table_name="order_items")
    op.drop_index("ix_books_title", table_name="books")
