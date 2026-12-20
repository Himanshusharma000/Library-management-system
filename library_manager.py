"""SQLite-backed library management CLI with testable database operations."""
from __future__ import annotations
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Iterator

class LibraryManager:
    """Manage books, members and loans in a local SQLite database."""
    def __init__(self, db_path: str | Path = "library.db") -> None:
        self.db_path = Path(db_path)
        self.initialize()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def initialize(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL CHECK (length(trim(name)) > 0),
                author TEXT NOT NULL CHECK (length(trim(author)) > 0),
                status TEXT NOT NULL DEFAULT 'Available'
                    CHECK (status IN ('Available', 'Issued'))
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL CHECK (length(trim(name)) > 0),
                phone TEXT NOT NULL DEFAULT ''
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS issues (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL REFERENCES books(id),
                member_id INTEGER NOT NULL REFERENCES members(id),
                issue_date TEXT NOT NULL,
                return_date TEXT
            )""")

    @staticmethod
    def _required(value: str, field: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError(f"{field} cannot be empty.")
        return cleaned

    def add_book(self, name: str, author: str) -> int:
        name = self._required(name, "Book name")
        author = self._required(author, "Author name")
        with self._connection() as conn:
            cursor = conn.execute(
                "INSERT INTO books(name, author, status) VALUES (?, ?, 'Available')",
                (name, author))
            return int(cursor.lastrowid)

    def add_member(self, name: str, phone: str = "") -> int:
        name = self._required(name, "Member name")
        with self._connection() as conn:
            cursor = conn.execute(
                "INSERT INTO members(name, phone) VALUES (?, ?)",
                (name, phone.strip()))
            return int(cursor.lastrowid)

    def list_books(self) -> list[dict]:
        with self._connection() as conn:
            return [dict(row) for row in conn.execute(
                "SELECT id, name, author, status FROM books ORDER BY id").fetchall()]

    def list_members(self) -> list[dict]:
        with self._connection() as conn:
            return [dict(row) for row in conn.execute(
                "SELECT id, name, phone FROM members ORDER BY id").fetchall()]

    def issue_book(self, book_id: int, member_id: int) -> int:
        with self._connection() as conn:
            book = conn.execute("SELECT status FROM books WHERE id = ?", (book_id,)).fetchone()
            if book is None:
                raise ValueError("Book not found.")
            member = conn.execute("SELECT id FROM members WHERE id = ?", (member_id,)).fetchone()
            if member is None:
                raise ValueError("Member not found.")
            if book["status"] == "Issued":
                raise ValueError("Book is already issued.")
            cursor = conn.execute(
                "INSERT INTO issues(book_id, member_id, issue_date) VALUES (?, ?, ?)",
                (book_id, member_id, date.today().isoformat()))
            conn.execute("UPDATE books SET status = 'Issued' WHERE id = ?", (book_id,))
            return int(cursor.lastrowid)

    def return_book(self, book_id: int) -> None:
        with self._connection() as conn:
            issue = conn.execute(
                "SELECT id FROM issues WHERE book_id = ? AND return_date IS NULL "
                "ORDER BY id DESC LIMIT 1", (book_id,)).fetchone()
            if issue is None:
                raise ValueError("No active issue record exists for this book.")
            conn.execute("UPDATE issues SET return_date = ? WHERE id = ?",
                         (date.today().isoformat(), issue["id"]))
            conn.execute("UPDATE books SET status = 'Available' WHERE id = ?", (book_id,))

    def issue_history(self) -> list[dict]:
        with self._connection() as conn:
            rows = conn.execute("""SELECT i.id, b.name AS book, m.name AS member,
                i.issue_date, i.return_date
                FROM issues i JOIN books b ON b.id = i.book_id
                JOIN members m ON m.id = i.member_id ORDER BY i.id DESC""").fetchall()
            return [dict(row) for row in rows]


def _print_rows(rows: list[dict], columns: tuple[str, ...]) -> None:
    if not rows:
        print("No records found.")
        return
    for row in rows:
        print(" | ".join(f"{column}: {row[column] or '—'}" for column in columns))


def main() -> None:
    manager = LibraryManager()
    actions = {"1": "Add book", "2": "View books", "3": "Add member",
               "4": "View members", "5": "Issue book", "6": "Return book",
               "7": "Issue history", "8": "Exit"}
    while True:
        print("\n===== LIBTrack — Library Manager =====")
        for key, label in actions.items():
            print(f"{key}. {label}")
        choice = input("Choose (1-8): ").strip()
        try:
            if choice == "1":
                record_id = manager.add_book(input("Book name: "), input("Author: "))
                print(f"Book added with ID {record_id}.")
            elif choice == "2":
                _print_rows(manager.list_books(), ("id", "name", "author", "status"))
            elif choice == "3":
                record_id = manager.add_member(input("Member name: "), input("Phone (optional): "))
                print(f"Member added with ID {record_id}.")
            elif choice == "4":
                _print_rows(manager.list_members(), ("id", "name", "phone"))
            elif choice == "5":
                manager.issue_book(int(input("Book ID: ")), int(input("Member ID: ")))
                print("Book issued successfully.")
            elif choice == "6":
                manager.return_book(int(input("Book ID: ")))
                print("Book returned successfully.")
            elif choice == "7":
                _print_rows(manager.issue_history(),
                            ("id", "book", "member", "issue_date", "return_date"))
            elif choice == "8":
                print("Goodbye.")
                break
            else:
                print("Choose a number from 1 to 8.")
        except (ValueError, sqlite3.Error) as error:
            print(f"Could not complete that action: {error}")


if __name__ == "__main__":
    main()
