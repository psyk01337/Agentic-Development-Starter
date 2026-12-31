# Sample App

A small notes app: a page to write a note, an API that checks and stores it, and tests that use it like a person would. Change it into your own app one piece at a time.

```text
app/
  frontend/   Next.js pages, and the browser tests in frontend/e2e/
  backend/    FastAPI, the database code, and its tests
  check.py    runs every check below
```

## Check That It Works

From the project folder:

```bash
python app/check.py
```

It installs the packages, then runs the style checks, the API tests, a production build, and the browser tests on a desktop and a phone screen. It stops at the first problem and ends with `All checks passed.` when everything works. Screenshots land in `app/frontend/playwright-report/`.

The browser tests prove that:

- a saved note is still there after a reload
- the app works with the keyboard alone
- bad input is explained, kept in the box, and not saved
- the page says so when the API is down
- the page loads within its speed budget, has no accessibility problems axe can detect, and logs no errors

They need ports 3100, 3101, and 8100 to be free.

## Run It

Run the check once first; it installs the packages. Then use two terminals.

The API, on <http://127.0.0.1:8000/docs>:

```bash
cd app/backend
uv run alembic upgrade head
uv run uvicorn notes_api.main:app --reload
```

The page, on <http://localhost:3000>:

```bash
cd app/frontend
pnpm dev
```

Your notes are stored in `app/backend/notes.db`, which Git ignores. The tests use their own temporary database.

## When You Change It

- **The API:** `check.py` regenerates the TypeScript types in `frontend/src/lib/api/`. If they changed, it stops so you can review them; run it again to continue. Do not edit those files by hand.
- **The database:** edit `models.py`, then run `uv run alembic revision --autogenerate -m "what changed"` in `app/backend` and read the file it writes.
- **What a screen does:** change its test in `frontend/e2e/` in the same step.

## What It Does Not Do

- **No accounts.** Anyone who can reach the app can read and add notes. Add sign-in, and a test that one user cannot read another's data, before putting it online.
- **SQLite only.** `DATABASE_URL` selects another database, but only SQLite has been tested, and the others also need a driver.
- **No deployment.** It has not been set up for any host.
