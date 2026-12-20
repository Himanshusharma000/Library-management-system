# LIBTrack — Library Management System

A Python command-line application using SQLite to manage books, members and issue/return history. The database layer is separated from the menu so the core workflows can be tested independently.

## Features

- Add and list books and members
- Issue an available book to a registered member
- Prevent issuing a book that is already issued
- Return an active loan and restore book availability
- View joined issue/return history
- Validate required fields and referenced book/member IDs
- Persist records in a local SQLite database

## Tech Stack

Python 3.10+ · SQLite · SQL · unittest

## Run

```bash
python "project python.py"
```

The application creates `library.db` beside the Python files. This database is local runtime data and should not be committed.

## Run Automated Tests

```bash
python -m unittest -v
```

The tests use temporary databases and do not modify your personal library database.

## Project Structure

```text
Library-management-system/
├── library_manager.py       # SQLite operations and CLI
├── project python.py        # Backward-compatible entry point
├── test_library_manager.py  # Automated database tests
├── TESTING.md
└── README.md
```

## What This Demonstrates

CRUD operations, relational data modelling, SQL joins, referential checks, transaction handling, input validation, modular Python design and unit testing.

## Scope and Limitations

This is a local single-user CLI prototype. It does not include a web interface, login system, cloud database, fine calculation or concurrent multi-user access.
