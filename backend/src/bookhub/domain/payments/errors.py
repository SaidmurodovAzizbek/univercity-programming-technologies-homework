from bookhub.domain.shared.errors import DomainError


class PaymentError(DomainError):
    pass


class InvalidPaymentDetailsError(PaymentError):
    pass


class PaymentDeclinedError(PaymentError):
    pass
