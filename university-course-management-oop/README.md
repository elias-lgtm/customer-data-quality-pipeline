# University Course Management System (OOP)

A Python command-line project that models a small university's students, courses, and enrollment relationships using object-oriented programming.

This is the original in-memory OOP learning project. It is separate from the database-backed University Management API in the parent portfolio.

## Features

- Register and list students
- Create and list courses
- Search for a student
- Enroll a student in a course
- Prevent duplicate enrollments
- Remove an enrollment
- View students registered in a course
- Remove students or courses while keeping both sides of relationships consistent
- Validate student age, identifiers, course codes, and credit hours

## OOP concepts demonstrated

- Classes and objects
- Constructors and instance attributes
- Encapsulation through controlled relationship methods
- Composition/coordination through the University class
- Object references and communication between objects
- Validation and exception handling

## Requirements

- Python 3.10+
- No third-party dependencies

## Run

From this directory:

```bash
python main.py
```

The app loads a small set of fictional demonstration records when it starts. Data is kept in memory and is reset when the process exits.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
university-course-management-oop/
├── student.py
├── course.py
├── university.py
├── main.py
├── tests/
│   └── test_university.py
└── README.md
```

## Scope

This project is intentionally an in-memory OOP version. It does not provide persistent storage, authentication, a web API, grades, or attendance. For the database-backed version, see the [University Management API](../university-management-api/).

## Author

Elias Abdu — https://github.com/elias-lgtm
