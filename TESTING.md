# LIBTrack — Test Plan

## Automated tests

Run:

```bash
python -m unittest -v
```

The test suite uses a temporary SQLite database and covers:

- Creating and listing books and members
- Rejecting blank book/member names
- Issuing an available book
- Preventing a second active issue for the same book
- Rejecting unknown book and member IDs
- Returning a book and recording its return date
- Rejecting a return when no active loan exists

## Manual CLI checks

1. Run `python "project python.py"`.
2. Add a book and a member.
3. Issue the book to that member.
4. Try to issue it again; the application should reject the request.
5. Return the book and view the issue history.
6. Restart the application and confirm that the records persist.

## Known boundaries

- The app is a local single-user command-line prototype.
- It does not provide authentication, network access, or concurrent multi-user operation.
- Phone numbers are optional contact text and are not validated against a country-specific format.
- Existing databases created by an earlier version are reused; back up `library.db` before schema changes.
