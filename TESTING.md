# LIBTrack — Test Plan and Known Limitations

## Current implementation inspected

The current entry point is `project python.py`. It uses Python's `sqlite3` module and provides a command-line menu for adding/viewing books and members, issuing/returning books, and viewing issue history.

## Run

```bash
python3 "project python.py"
```

The program creates `library.db` in the current working directory.

## Manual acceptance checks

1. Add a book and confirm it appears in View Books.
2. Add a member and confirm it appears in View Members.
3. Issue an available book to a valid member.
4. Attempt to issue the same book again.
5. Return an issued book.
6. Attempt to return a book that is not currently issued.
7. View issue history before and after a return.
8. Exit and restart the application; confirm the database persists.

## Limitations identified in the inspected source

- The database connection is created at module import time.
- Foreign-key enforcement is not enabled explicitly.
- Member existence and blank input validation need stronger checks.
- Database operations and user interaction are tightly coupled, which makes automated tests difficult.
- The application is a local CLI prototype; it has no web interface or multi-user authentication.

## Next development milestones

Separate database operations from the menu, add schema constraints and foreign-key checks, validate inputs, use transactions for issue/return operations, and add automated unit tests.
