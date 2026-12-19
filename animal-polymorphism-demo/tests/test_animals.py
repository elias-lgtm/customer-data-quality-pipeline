import unittest

from animals import Animal, AnimalShelter, Bird, Cat, Dog


class AnimalTests(unittest.TestCase):
    def test_subclasses_provide_different_behaviors(self):
        self.assertEqual(Dog("Buddy").make_sound(), "Woof!")
        self.assertEqual(Cat("Milo").make_sound(), "Meow!")
        self.assertEqual(Bird("Sky").make_sound(), "Chirp!")

    def test_shelter_uses_polymorphic_introductions(self):
        shelter = AnimalShelter()
        shelter.add_animal(Dog("Buddy"))
        shelter.add_animal(Cat("Milo"))

        introductions = shelter.introductions()
        self.assertEqual(len(introductions), 2)
        self.assertIn("Woof!", introductions[0])
        self.assertIn("Meow!", introductions[1])

    def test_abstract_animal_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            Animal("Unknown")

    def test_shelter_rejects_non_animal_objects(self):
        shelter = AnimalShelter()
        with self.assertRaises(TypeError):
            shelter.add_animal("dog")

    def test_name_must_not_be_empty(self):
        with self.assertRaises(ValueError):
            Dog("   ")


if __name__ == "__main__":
    unittest.main()
