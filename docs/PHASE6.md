# Phase 6 results

The isolated Playwright server uses the built frontend and a fixture-backed FileSure provider. Browser tests never call FileSure.

## Results

- Playwright in Chrome passed 8 tests. They cover the four-line example, search and filters, 360 px layout, API failure and retry, click-only lookup, keyboard focus, navigation and labels.
- Automated axe checks found no violations of the selected WCAG 2.0 and 2.1 A/AA rules on the checker, results, detail dialog, mobile view, methodology and privacy pages.
- The lowest sampled text contrast was 6.42:1. Automated checks and keyboard tests do not establish full WCAG conformance.
- Warm local API timing for 100 synthetic identifiers, with 3 warm-up requests and 20 measured requests, was median 7.3 ms, p95 8.8 ms and maximum 24.7 ms. Both the 300 ms p95 and 1 second targets passed in this run.
- The first retry test used an ambiguous alert selector. It was narrowed to the visible error message and the suite passed on rerun.

## Outstanding

CSV export is unavailable, so its end-to-end behavior was not tested. The security-focused checks previously identified were skipped as requested. Manual screen-reader testing remains outstanding.

## Reproduce

Build the frontend, activate the backend virtual environment, then set `$env:PLAYWRIGHT_PHASE6='1'` and `$env:PLAYWRIGHT_CHANNEL='chrome'` and run `npm run test:e2e` from `frontend`. The test server uses port 8001.

With a local API running on port 8001, run `python scripts/benchmark_validation.py` from `Backend` to repeat the timing. Use `--base-url` to select another local API.
