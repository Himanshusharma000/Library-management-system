"""Automated tests for the LIBTrack database layer."""
import tempfile
import unittest
from pathlib import Path
from library_manager import LibraryManager

class LibraryManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.manager = LibraryManager(Path(self.temp_dir.name) / "test.db")
        self.book_id = self.manager.add_book("Clean Code", "Robert C. Martin")
        self.member_id = self.manager.add_member("Aarav", "9999999999")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_list_records(self):
        self.assertEqual(self.manager.list_books()[0]["name"], "Clean Code")
        self.assertEqual(self.manager.list_members()[0]["name"], "Aarav")

    def test_rejects_blank_book_fields(self):
        with self.assertRaises(ValueError):
            self.manager.add_book("  ", "Author")
        with self.assertRaises(ValueError):
            self.manager.add_book("Title", " ")

    def test_issue_and_return_book(self):
        self.manager.issue_book(self.book_id, self.member_id)
        self.assertEqual(self.manager.list_books()[0]["status"], "Issued")
        self.manager.return_book(self.book_id)
        self.assertEqual(self.manager.list_books()[0]["status"], "Available")
        history = self.manager.issue_history()
        self.assertEqual(len(history), 1)
        self.assertIsNotNone(history[0]["return_date"])

    def test_prevents_double_issue(self):
        self.manager.issue_book(self.book_id, self.member_id)
        with self.assertRaisesRegex(ValueError, "already issued"):
            self.manager.issue_book(self.book_id, self.member_id)

    def test_rejects_unknown_book_and_member(self):
        with self.assertRaisesRegex(ValueError, "Book not found"):
            self.manager.issue_book(999, self.member_id)
        with self.assertRaisesRegex(ValueError, "Member not found"):
            self.manager.issue_book(self.book_id, 999)

    def test_rejects_return_when_not_issued(self):
        with self.assertRaisesRegex(ValueError, "No active issue"):
            self.manager.return_book(self.book_id)

if __name__ == "__main__":
    unittest.main()
