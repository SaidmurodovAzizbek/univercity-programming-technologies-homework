from typing import Protocol

from bookhub.domain.shared.errors import DomainError

MIN_PASSWORD_LENGTH = 8


class WeakPasswordError(DomainError):
    pass


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...

    def verify(self, password_hash: str, password: str) -> bool: ...

    def needs_rehash(self, password_hash: str) -> bool: ...


def ensure_password_is_strong(password: str) -> None:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise WeakPasswordError(f"Password must contain at least {MIN_PASSWORD_LENGTH} characters")
    if not any(char.isalpha() for char in password) or not any(char.isdigit() for char in password):
        raise WeakPasswordError("Password must contain both letters and digits")
