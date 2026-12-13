from abc import ABC, abstractmethod
from datetime import date

from bookhub.domain.accounts.errors import InsufficientFundsError
from bookhub.domain.accounts.models import Wallet
from bookhub.domain.payments.errors import InvalidPaymentDetailsError, PaymentDeclinedError
from bookhub.domain.payments.receipts import PaymentMethodType, PaymentReceipt
from bookhub.domain.shared.money import Money


class PaymentMethod(ABC):
    @property
    @abstractmethod
    def method_type(self) -> PaymentMethodType: ...

    @abstractmethod
    def _charge(self, amount: Money) -> str: ...

    def pay(self, amount: Money) -> PaymentReceipt:
        if amount.is_zero:
            raise InvalidPaymentDetailsError("Payment amount must be greater than zero")
        reference = self._charge(amount)
        return PaymentReceipt(method=self.method_type, amount=amount, reference=reference)


class CardPayment(PaymentMethod):
    def __init__(self, card_number: str, holder_name: str, expires_on: date) -> None:
        digits = card_number.replace(" ", "")
        if not self._is_valid_card_number(digits):
            raise InvalidPaymentDetailsError("Card number is invalid")
        if not holder_name.strip():
            raise InvalidPaymentDetailsError("Card holder name cannot be empty")
        self._card_number = digits
        self._holder_name = holder_name.strip().upper()
        self._expires_on = expires_on

    @property
    def masked_number(self) -> str:
        return f"**** **** **** {self._card_number[-4:]}"

    @property
    def holder_name(self) -> str:
        return self._holder_name

    @property
    def method_type(self) -> PaymentMethodType:
        return PaymentMethodType.CARD

    def _charge(self, amount: Money) -> str:
        if self._expires_on < date.today():
            raise PaymentDeclinedError(f"Card {self.masked_number} has expired")
        return f"CARD-{self._card_number[-4:]}"

    @staticmethod
    def _is_valid_card_number(digits: str) -> bool:
        if not digits.isdigit() or not 13 <= len(digits) <= 19:
            return False
        checksum = 0
        for position, char in enumerate(reversed(digits)):
            digit = int(char)
            if position % 2 == 1:
                digit = digit * 2 - 9 if digit > 4 else digit * 2
            checksum += digit
        return checksum % 10 == 0


class WalletPayment(PaymentMethod):
    def __init__(self, wallet: Wallet) -> None:
        self._wallet = wallet

    @property
    def method_type(self) -> PaymentMethodType:
        return PaymentMethodType.WALLET

    def _charge(self, amount: Money) -> str:
        try:
            self._wallet.withdraw(amount)
        except InsufficientFundsError as error:
            raise PaymentDeclinedError(str(error)) from error
        return "WALLET"


class GiftCardPayment(PaymentMethod):
    MIN_CODE_LENGTH = 8

    def __init__(self, code: str, balance: Money) -> None:
        normalized_code = code.strip().upper()
        if len(normalized_code) < self.MIN_CODE_LENGTH or not normalized_code.isalnum():
            raise InvalidPaymentDetailsError("Gift card code is invalid")
        self._code = normalized_code
        self._balance = balance

    @property
    def balance(self) -> Money:
        return self._balance

    @property
    def method_type(self) -> PaymentMethodType:
        return PaymentMethodType.GIFT_CARD

    def _charge(self, amount: Money) -> str:
        if self._balance < amount:
            raise PaymentDeclinedError(
                f"Gift card balance {self._balance} is less than requested {amount}"
            )
        self._balance -= amount
        return f"GIFT-{self._code[-4:]}"
