import unittest
from decimal import Decimal

from payment_methods import (
    BankTransferPayment,
    CardPayment,
    MobileMoneyPayment,
    PaymentService,
)


class PaymentServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = PaymentService()

    def test_each_payment_method_returns_a_reference(self):
        methods = [CardPayment(), MobileMoneyPayment(), BankTransferPayment()]
        for index, method in enumerate(methods, start=1):
            result = self.service.pay(
                method,
                Decimal("100.00"),
                "ETB",
                f"ORDER-{index}",
            )
            self.assertTrue(result["reference"])
            self.assertEqual(result["status"], "simulated")

    def test_rejects_zero_or_negative_amount(self):
        with self.assertRaises(ValueError):
            self.service.pay(CardPayment(), Decimal("0"), "ETB", "ORDER-1")
        with self.assertRaises(ValueError):
            self.service.pay(CardPayment(), Decimal("-1"), "ETB", "ORDER-2")

    def test_rejects_unsupported_currency(self):
        with self.assertRaises(ValueError):
            self.service.pay(CardPayment(), Decimal("10"), "XYZ", "ORDER-1")

    def test_rejects_duplicate_request_id(self):
        self.service.pay(CardPayment(), Decimal("10"), "ETB", "ORDER-1")
        with self.assertRaises(ValueError):
            self.service.pay(CardPayment(), Decimal("10"), "ETB", "ORDER-1")

    def test_rejects_non_payment_method(self):
        with self.assertRaises(TypeError):
            self.service.pay("card", Decimal("10"), "ETB", "ORDER-1")


if __name__ == "__main__":
    unittest.main()
