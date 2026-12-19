from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4


CENT = Decimal("0.01")


def to_money(value: Decimal) -> Decimal:
    amount = Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)
    if amount <= 0:
        raise ValueError("Payment amount must be greater than zero.")
    return amount


class PaymentMethod(ABC):
    """Common interface for simulated payment methods."""

    @abstractmethod
    def process(self, amount: Decimal, currency: str) -> str:
        """Simulate a payment and return a reference."""


class CardPayment(PaymentMethod):
    def process(self, amount: Decimal, currency: str) -> str:
        return f"CARD-{uuid4().hex[:12].upper()}"


class MobileMoneyPayment(PaymentMethod):
    def process(self, amount: Decimal, currency: str) -> str:
        return f"MOBILE-{uuid4().hex[:12].upper()}"


class BankTransferPayment(PaymentMethod):
    def process(self, amount: Decimal, currency: str) -> str:
        return f"BANK-{uuid4().hex[:12].upper()}"


class PaymentService:
    """Validate requests and dispatch to a selected payment method.

    This service simulates payment references only. It does not connect to
    a bank, card network, mobile-money provider, or payment gateway.
    """

    SUPPORTED_CURRENCIES = {"ETB", "USD", "EUR"}

    def __init__(self):
        self._processed_requests: dict[str, dict] = {}

    def pay(
        self,
        method: PaymentMethod,
        amount: Decimal,
        currency: str,
        request_id: str,
    ) -> dict:
        if not isinstance(method, PaymentMethod):
            raise TypeError("A supported PaymentMethod implementation is required.")

        normalized_amount = to_money(amount)
        normalized_currency = currency.strip().upper()
        if normalized_currency not in self.SUPPORTED_CURRENCIES:
            raise ValueError("Unsupported currency.")
        if not request_id or not request_id.strip():
            raise ValueError("Request ID is required.")

        request_id = request_id.strip()
        if request_id in self._processed_requests:
            raise ValueError("This request ID has already been processed.")

        # Polymorphism: the service calls the same interface for each method.
        reference = method.process(normalized_amount, normalized_currency)
        result = {
            "request_id": request_id,
            "reference": reference,
            "amount": str(normalized_amount),
            "currency": normalized_currency,
            "method": method.__class__.__name__,
            "status": "simulated",
        }
        self._processed_requests[request_id] = result
        return result
