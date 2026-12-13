from uuid import UUID

from bookhub.domain.shared.errors import DomainError, EntityNotFoundError


class UserNotFoundError(EntityNotFoundError):
    def __init__(self, user_id: UUID) -> None:
        super().__init__("User", user_id)


class InvalidUserError(DomainError):
    pass


class DuplicateEmailError(DomainError):
    def __init__(self, email: str) -> None:
        super().__init__(f"User with email '{email}' already exists")
        self.email = email


class InsufficientFundsError(DomainError):
    pass


class InvalidCredentialsError(DomainError):
    def __init__(self) -> None:
        super().__init__("Email or password is incorrect")
