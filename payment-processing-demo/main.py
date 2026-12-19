from decimal import Decimal

from payment_methods import (
    BankTransferPayment,
    CardPayment,
    MobileMoneyPayment,
    PaymentService,
)


def main() -> None:
    service = PaymentService()
    examples = [
        (CardPayment(), Decimal("1250.00"), "ETB", "ORDER-1001"),
        (MobileMoneyPayment(), Decimal("450.50"), "ETB", "ORDER-1002"),
        (BankTransferPayment(), Decimal("90.00"), "USD", "ORDER-1003"),
    ]

    print("=== Simulated Payment Processing ===")
    for method, amount, currency, request_id in examples:
        result = service.pay(method, amount, currency, request_id)
        print(result)


if __name__ == "__main__":
    main()
