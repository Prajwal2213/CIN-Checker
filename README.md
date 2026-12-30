# CIN & LLPIN Checker

Check the structure of Indian CINs and LLPINs, decode CIN segments, and optionally request a FileSure sandbox record. A valid format does not establish registration or current status.

## Requirements

- Python 3.12
- Node.js 22.12 or newer and npm
- A modern browser
- An optional FileSure test key for record lookup

## Run from a clean clone

Run these commands from the repository root. They build the static frontend and serve it with FastAPI on the same origin.

### Windows PowerShell

```powershell
python -m venv Backend/.venv
.\Backend\.venv\Scripts\python.exe -m pip install -r Backend/requirements-dev.txt
Copy-Item Backend/.env.example Backend/.env
Copy-Item frontend/.env.example frontend/.env.local
Push-Location frontend
npm ci --no-audit --no-fund
npm run build
Pop-Location
.\Backend\.venv\Scripts\python.exe -m uvicorn app.serve:app --app-dir Backend --host 127.0.0.1 --port 8000
```

### macOS or Linux

```bash
python3.12 -m venv Backend/.venv
Backend/.venv/bin/python -m pip install -r Backend/requirements-dev.txt
cp Backend/.env.example Backend/.env
cp frontend/.env.example frontend/.env.local
(cd frontend && npm ci --no-audit --no-fund && npm run build)
Backend/.venv/bin/python -m uvicorn app.serve:app --app-dir Backend --host 127.0.0.1 --port 8000
```

Open [http://localhost:8000](http://localhost:8000). The health endpoint is [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health). Stop the server with Ctrl+C. Rebuild the frontend after changing its source or public environment settings.

These copy commands are for a fresh clone. Keep existing local environment files if you already have them.

## Configuration

`Backend/.env` is optional for format validation. To enable sandbox lookup, set `FILESURE_API_KEY` to a FileSure test key and `VERIFICATION_PROVIDER=filesure`. Use `null` for the provider to disable lookup. Live keys are rejected. Keep the key in the backend environment and never add it to frontend settings.

`frontend/.env.local` sets the public `NEXT_PUBLIC_API_BASE_URL` at build time. The default `/api/v1` works with the same-origin server above. A separately hosted frontend needs a reachable API and appropriate origin handling supplied by the deployment operator. The current API does not implement CORS or rate limiting.

## Tests

From the repository root on Windows

```powershell
Push-Location Backend
.\.venv\Scripts\python.exe -m pytest -q --cov=app --cov-report=term
Pop-Location
Push-Location frontend
npm test
npm run build
$env:PATH = "$PWD\..\Backend\.venv\Scripts;$env:PATH"
$env:PLAYWRIGHT_PHASE6 = '1'
$env:PLAYWRIGHT_CHANNEL = 'chrome'
npm run test:e2e
Pop-Location
```

On macOS or Linux

```bash
(cd Backend && .venv/bin/python -m pytest -q --cov=app --cov-report=term)
export PATH="$PWD/Backend/.venv/bin:$PATH"
export PLAYWRIGHT_PHASE6=1
export PLAYWRIGHT_CHANNEL=chrome
(cd frontend && npm test && npm run build && npm run test:e2e)
```

The browser suite uses an installed Chrome with `PLAYWRIGHT_CHANNEL=chrome`. Alternatively, unset that variable and install Playwright Chromium with `npx playwright install chromium` from `frontend`. The phase 6 suite starts an isolated server on port 8001 and uses a fixture-backed provider. It does not call FileSure. Browser tests require the static build and the backend virtual environment on PATH.

For a local timing run, start an API on port 8001 and run `python scripts/benchmark_validation.py` from `Backend` with its virtual environment active. See [phase 6 results](docs/PHASE6.md) for measured results and limitations.

## API and behavior

| Endpoint | Purpose |
| --- | --- |
| `GET /api/v1/health` | Service status and version |
| `POST /api/v1/validate` | One identifier in `{"identifier":"…"}` |
| `POST /api/v1/validate/bulk` | Up to 100 items in `{"identifiers":["…"]}` |
| `POST /api/v1/lookup` | Validate one identifier, then request a sandbox record |

Validation returns structured results in input order. Invalid formats are normal HTTP 200 results. Requests over 32 KB return 413, and an oversized batch returns 422. Lookup is explicit, uses a five-second timeout with one transport retry, and has no cache. Bulk validation never calls FileSure. A 404 from the detail source means no record was returned.

The rules are in `Backend/app/core` and versioned code tables in `Backend/app/mappings`. Unknown, correctly shaped state and class codes produce warnings. Industry codes remain numeric because no NIC-2008 file was supplied. See [FileSure integration](docs/FILESURE.md) for response differences.

## Deployment configuration

The [Dockerfile](Backend/Dockerfile) builds the static frontend and runs FastAPI in one image. This is the supported same-origin configuration. From the repository root you can build and run it locally

```bash
docker build -f Backend/Dockerfile -t cin-llpin-checker:local .
docker run --rm -p 8000:8000 cin-llpin-checker:local
```

For optional lookup, supply the backend environment file to `docker run` with `--env-file Backend/.env`. The image defaults to port 8000 and honors `PORT`.

[`render.yaml`](render.yaml) describes the combined Docker web service and health check. Automatic deploys are disabled. The FileSure key is requested separately by Render during initial Blueprint setup. No deployment has been performed.

[`frontend/vercel.json`](frontend/vercel.json) describes a standalone static export with `frontend` as the project root and `out` as the output directory. A standalone static host needs a separately reachable API and origin routing or browser-origin support. Those deployment-specific settings are not supplied here. The combined Docker service avoids that dependency.

Platform references are [Render Blueprint specification](https://render.com/docs/blueprint-spec) and [Vercel build configuration](https://vercel.com/docs/builds/configure-a-build).

## Status and limitations

- CSV download exports the currently filtered results as `results.csv` with a UTF-8 BOM. Spreadsheet formula handling remains unimplemented.
- Rate limiting, CORS and log-redaction controls remain unimplemented or unverified. Do not treat this build as production-ready.
- The [data.gov.in master-data snapshot](docs/data-gov-master-audit.json) was scanned in full. The user confirmed the data audit is complete. Manual MCA spot checks and authoritative format confirmation were not independently verified.
- The user confirms production deployment is working and has waived the rollback trial.
- Automated accessibility checks passed. Manual screen-reader testing remains outstanding.

The [Definition of Done assessment](docs/DEFINITION_OF_DONE.md) records each blueprint item and its status. The [project plan](docs/PLAN.md) records the agreed assumptions.

## Repeat the master-data audit

On Windows with PowerShell 7 and the backend virtual environment installed, set `DATA_GOV_API_KEY` or `DATA_GOV_IN_API_KEY` in `Backend/.env`, then run `pwsh -NoProfile -File Backend/scripts/audit_master_data.ps1` from the repository root. The scan pages through the official dataset and saves aggregate counts to `docs/data-gov-master-audit.json`. It can take around 20 minutes. No source identifiers are saved. A failed or incomplete scan does not replace the report.
