from bookhub.core.config import get_settings
from bookhub.infrastructure.persistence.database import (
    create_database_engine,
    create_session_factory,
)
from bookhub.infrastructure.persistence.seed import seed_database


def main() -> None:
    settings = get_settings()
    engine = create_database_engine(settings.database_url, echo=settings.database_echo)
    with create_session_factory(engine)() as session:
        summary = seed_database(session)
    engine.dispose()

    if summary is None:
        print("Ma'lumotlar bazasi allaqachon to'ldirilgan")
        return
    print(
        f"Qo'shildi: {summary.books} ta kitob, {summary.users} ta foydalanuvchi, "
        f"{summary.purchases} ta xarid"
    )


if __name__ == "__main__":
    main()
