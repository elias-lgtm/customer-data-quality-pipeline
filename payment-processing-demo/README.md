# Payment Processing Demonstration

A Python OOP exercise demonstrating abstraction, inheritance, polymorphism, monetary validation, and duplicate request protection through simulated payment methods.

## Features

- Abstract `PaymentMethod` interface
- Card, mobile-money, and bank-transfer implementations
- Shared payment service dispatches through polymorphism
- Decimal amounts rounded to two decimal places
- Basic currency and amount validation
- Duplicate request ID protection within the running process
- Unit tests using Python's standard-library `unittest`

## Run

```bash
python main.py
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Important scope and safety note

This is a **simulation only**. It generates reference strings and does not move money or connect to a bank, card network, mobile-money provider, or payment gateway. Its in-memory duplicate-request check is not a production idempotency mechanism. Do not use it to process real payments.

## OOP concepts demonstrated

- Abstraction through the `PaymentMethod` abstract base class
- Inheritance through concrete payment method classes
- Method overriding
- Runtime polymorphism in `PaymentService`
- Encapsulation of request validation and duplicate tracking

## Author

Elias Abdu — https://github.com/elias-lgtm
