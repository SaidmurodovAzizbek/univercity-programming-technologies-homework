class DomainError(Exception):
    pass


class EntityNotFoundError(DomainError):
    def __init__(self, entity_name: str, entity_id: object) -> None:
        super().__init__(f"{entity_name} with id '{entity_id}' was not found")
        self.entity_name = entity_name
        self.entity_id = entity_id


class InvalidMoneyError(DomainError):
    pass


class CurrencyMismatchError(DomainError):
    pass
