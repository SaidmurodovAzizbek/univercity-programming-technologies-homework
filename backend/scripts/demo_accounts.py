from bookhub.domain.accounts.errors import DuplicateEmailError
from bookhub.domain.accounts.models import Role
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.repositories.in_memory import InMemoryUserRepository
from bookhub.services.account_service import AccountService


def main() -> None:
    accounts = AccountService(InMemoryUserRepository())

    admin = accounts.register("admin@bookhub.uz", "Kutubxona Administratori", Role.ADMIN)
    reader = accounts.register("reader@bookhub.uz", "Ali Valiyev")
    print(f"{admin.full_name}: rol={admin.role}, admin={admin.is_admin}")
    print(f"{reader.full_name}: rol={reader.role}, admin={reader.is_admin}")

    balance = accounts.top_up_wallet(reader.id, Money.of(100_000))
    print(f"Hamyon to'ldirildi: {balance}")

    try:
        accounts.register("READER@bookhub.uz", "Boshqa foydalanuvchi")
    except DuplicateEmailError as error:
        print(f"Xato: {error}")


if __name__ == "__main__":
    main()
