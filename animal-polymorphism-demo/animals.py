from abc import ABC, abstractmethod


class Animal(ABC):
    """Abstract base class for animals in the demonstration."""

    def __init__(self, name: str):
        if not name or not name.strip():
            raise ValueError("Animal name cannot be empty.")
        self.name = name.strip()

    @abstractmethod
    def make_sound(self) -> str:
        """Return the sound made by this animal."""

    @abstractmethod
    def move(self) -> str:
        """Describe how this animal moves."""

    def introduce(self) -> str:
        return f"{self.name}: {self.make_sound()} I {self.move()}."


class Dog(Animal):
    def make_sound(self) -> str:
        return "Woof!"

    def move(self) -> str:
        return "run on four legs"


class Cat(Animal):
    def make_sound(self) -> str:
        return "Meow!"

    def move(self) -> str:
        return "walk quietly"


class Bird(Animal):
    def make_sound(self) -> str:
        return "Chirp!"

    def move(self) -> str:
        return "fly with my wings"


class AnimalShelter:
    """Store animals and demonstrate polymorphic behavior."""

    def __init__(self):
        self._animals: list[Animal] = []

    def add_animal(self, animal: Animal) -> None:
        if not isinstance(animal, Animal):
            raise TypeError("Only Animal objects can be added.")
        self._animals.append(animal)

    def introductions(self) -> list[str]:
        # The same method call invokes the correct subclass implementation.
        return [animal.introduce() for animal in self._animals]

    def animals(self) -> tuple[Animal, ...]:
        return tuple(self._animals)
