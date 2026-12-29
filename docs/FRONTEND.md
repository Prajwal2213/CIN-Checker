# Running the checker locally

Build the static frontend from `frontend` with `npm ci` and `npm run build`.

From `backend`, install the Python dependencies and run `python -m uvicorn app.serve:app --reload`. Open `http://localhost:8000`. The optional `app.serve` entry point serves the exported pages and API from the same origin. Rebuild the frontend after changing its source.

The default API base is `/api/v1`. Set `NEXT_PUBLIC_API_BASE_URL` before building if the deployed frontend has a different API location. The setting is public and must never contain a key.

The interface currently supports copying. CSV export remains unavailable until its formula-escaping control is independently implemented and tested.

For the API-backed browser smoke test, build the frontend first, activate the backend virtual environment, and run `PLAYWRIGHT_API_SERVER=1 npm run test:e2e` from `frontend`. On PowerShell, set `$env:PLAYWRIGHT_API_SERVER='1'` before running the command. Set `PLAYWRIGHT_CHANNEL=chrome` to use an installed Chrome.
