from animals import AnimalShelter, Bird, Cat, Dog


def main() -> None:
    shelter = AnimalShelter()
    shelter.add_animal(Dog("Buddy"))
    shelter.add_animal(Cat("Milo"))
    shelter.add_animal(Bird("Sky"))

    print("=== Animal Polymorphism Demonstration ===")
    for introduction in shelter.introductions():
        print(introduction)


if __name__ == "__main__":
    main()
