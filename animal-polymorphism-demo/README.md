# Animal Polymorphism Demonstration

A small Python OOP project demonstrating abstraction, inheritance, method overriding, and polymorphism.

## Features

- Abstract `Animal` base class
- `Dog`, `Cat`, and `Bird` subclasses
- Overridden sound and movement methods
- `AnimalShelter` stores different animal objects through one shared interface
- Basic input/type validation
- Unit tests using Python's standard-library `unittest`

## Run

```bash
python main.py
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Concepts demonstrated

The shelter stores different subclasses as `Animal` objects. Calling `introduce()` on each object produces behavior from the object's concrete class. This demonstrates runtime polymorphism through method overriding.

## Scope

This is an educational OOP demonstration, not an animal shelter management product. It does not store records persistently or manage adoption, medical care, or inventory.

## Author

Elias Abdu — https://github.com/elias-lgtm
