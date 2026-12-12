from bookhub.domain.accounts.errors import DuplicateEmailError, InvalidCredentialsError
from bookhub.domain.accounts.models import Role
from bookhub.domain.shared.money import Money
from bookhub.infrastructure.repositories.in_memory import InMemoryUserRepository
from bookhub.infrastructure.security.argon2_hasher import Argon2PasswordHasher
from bookhub.services.account_service import AccountService


def main() -> None:
    accounts = AccountService(InMemoryUserRepository(), Argon2PasswordHasher())

    admin = accounts.register(
        "admin@bookhub.uz", "Kutubxona Administratori", "Admin2026pass", Role.ADMIN
    )
    reader = accounts.register("reader@bookhub.uz", "Ali Valiyev", "Kitobxon2026")
    print(f"{admin.full_name}: rol={admin.role}, admin={admin.is_admin}")
    print(f"{reader.full_name}: rol={reader.role}, admin={reader.is_admin}")

    balance = accounts.top_up_wallet(reader.id, Money.of(100_000))
    print(f"Hamyon to'ldirildi: {balance}")
    print(f"Parol hash: {reader.password_hash[:40]}...")
    print(f"Kirish: {accounts.authenticate('reader@bookhub.uz', 'Kitobxon2026').full_name}")
    try:
        accounts.authenticate("reader@bookhub.uz", "notogri123")
    except InvalidCredentialsError as error:
        print(f"Xato: {error}")

    try:
        accounts.register("READER@bookhub.uz", "Boshqa foydalanuvchi", "Boshqa2026")
    except DuplicateEmailError as error:
        print(f"Xato: {error}")


if __name__ == "__main__":
    main()
