import sqlite3

from database import DatabaseManager
from library import LibraryService


def print_books(books):
    if not books:
        print("No books found.")
        return

    print("\n--- Book Catalogue ---")
    for book in books:
        year = book["publication_year"] or "Not recorded"
        print(
            f'{book["isbn"]} | {book["title"]} | {book["author"]} '
            f'| Year: {year} | Available: '
            f'{book["copies_available"]}/{book["copies_total"]}'
        )


def print_members(members):
    if not members:
        print("No members registered.")
        return

    print("\n--- Library Members ---")
    for member in members:
        print(
            f'{member["member_id"]} | {member["full_name"]} '
            f'| {member["email"]} | {member["phone"] or "No phone"}'
        )


def main():
    database = None

    try:
        database = DatabaseManager()
        library = LibraryService(database)

        while True:
            print("\n========== LIBRARY MANAGEMENT SYSTEM ==========")
            print("1. Add a book")
            print("2. View book catalogue")
            print("3. Register a member")
            print("4. View members")
            print("5. Borrow a book")
            print("6. View active loans")
            print("7. Return a book")
            print("8. Exit")

            choice = input("Choose an option (1-8): ").strip()

            try:
                if choice == "1":
                    isbn = input("ISBN: ")
                    title = input("Title: ")
                    author = input("Author: ")
                    year_text = input("Publication year (leave blank if unknown): ").strip()
                    year = int(year_text) if year_text else None
                    copies = int(input("Number of copies: "))
                    library.add_book(isbn, title, author, copies, year)
                    print("Book added successfully.")

                elif choice == "2":
                    print_books(library.list_books())

                elif choice == "3":
                    name = input("Member full name: ")
                    email = input("Member email: ")
                    phone = input("Phone (optional): ").strip() or None
                    member_id = library.register_member(name, email, phone)
                    print(f"Member registered. Member ID: {member_id}")

                elif choice == "4":
                    print_members(library.list_members())

                elif choice == "5":
                    isbn = input("Book ISBN: ")
                    member_id = int(input("Member ID: "))
                    due_date = input("Due date (YYYY-MM-DD): ").strip()
                    loan_id = library.borrow_book(isbn, member_id, due_date)
                    print(f"Book borrowed successfully. Loan ID: {loan_id}")

                elif choice == "6":
                    loans = library.list_active_loans()
                    if not loans:
                        print("There are no active loans.")
                    else:
                        print("\n--- Active Loans ---")
                        for loan in loans:
                            print(
                                f'Loan {loan["loan_id"]} | {loan["title"]} '
                                f'({loan["isbn"]}) | {loan["full_name"]} '
                                f'| Borrowed: {loan["borrowed_on"]} '
                                f'| Due: {loan["due_date"]}'
                            )

                elif choice == "7":
                    loan_id = int(input("Loan ID to return: "))
                    library.return_book(loan_id)
                    print("Book returned successfully.")

                elif choice == "8":
                    print("Goodbye.")
                    break

                else:
                    print("Invalid choice. Select a number from 1 to 8.")

            except ValueError as error:
                print(f"Input or operation error: {error}")
            except sqlite3.IntegrityError as error:
                print(f"Database rule violation: {error}")
            except sqlite3.Error as error:
                print(f"Database error: {error}")

    except (OSError, sqlite3.Error) as error:
        print(f"Could not start the library application: {error}")

    finally:
        if database is not None:
            database.close()


if __name__ == "__main__":
    main()
