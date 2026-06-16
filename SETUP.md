SETUP — Quick dev and CI notes

Run these common commands from the `backend/` directory.

Install and sync dev dependencies:

```powershell
uv sync --group dev
```

Run backend tests:

```powershell
uv run test
```

Run the app locally (module entry):

```powershell
uv run -m core
```

CI expectations:

- Backend: run tests and type checks; fail if they fail.
- Frontend: install node deps (pnpm), run tests and linting.

Keep `TASKS.md` as the source of truth for next implementation steps.