# CIN & LLPIN Checker: Engineering Blueprint

Prepared for Prajwal M · 28 December 2026 · Planning only, no application code

## Read this first

The project is feasible. Format validation and decoding need no external service. Record verification is the hard part.

Five findings shape the design:

1. **No official public MCA API was found.** Company records will come from the FileSure API, a paid commercial service (section 5).
2. **I found no authoritative MCA specification** for CIN or LLPIN segments, state codes or class codes. The rules below rest on secondary sources that agree on the overall shape and disagree on some codes. Your validation reference is now the working rule set, and it says itself that it is not an MCA specification.
3. **State codes have variants** (OR/OD, TG/TS, CG/CT). A naive list of current abbreviations would reject real companies.
4. **Design basics are set.** Section 11 uses Geist and your three colours. Sizes and spacing follow Tailwind’s standard scale.
5. **The stack is confirmed.** Next.js for the frontend (React, plain JavaScript, Tailwind CSS) and Python with FastAPI for the backend.

Confidence labels used below: **Confirmed** (consistent across several sources), **Disputed** (sources differ), **Assumption** (my design choice), **Unknown**.

## 1. Product requirements (PRD)

**Problem.** People receive CINs and LLPINs on invoices, contracts and vendor forms and cannot quickly tell whether they are well formed or what they encode.

**Users.** Founders and finance staff checking vendors, CA and CS professionals cleaning lists, developers and students.

**Promise.** “We tell you whether an identifier is well formed and what it encodes. We say separately whether any record was checked.”

**In scope for v1:** single and bulk validation, CIN decoding, LLPIN structural check, specific errors, search and filter, copy, CSV export, and on-demand company lookup through FileSure.

**Out of scope for v1:** accounts, history, directors, financials, charges, filings, FCRN and FLLPIN validation (report as unsupported), JSON export.

**Success measures:** no real identifier in the audit sample is rejected; every invalid result names a reason; 100 identifiers return in under 1 second on a warm server.

## 2. Functional and non-functional requirements

| ID | Functional requirement | Priority |
| --- | --- | --- |
| F1 | Detect CIN, LLPIN or unknown for each line | Must |
| F2 | Validate and return every applicable error | Must |
| F3 | Decode structurally valid CINs | Must |
| F4 | Bulk input, one per line, with total, valid and invalid counts | Must |
| F5 | Flag duplicates but still show each line | Must |
| F6 | Detail view with segment breakdown | Must |
| F7 | Search, filter, clear, copy one, copy all, CSV | Must |
| F8 | Loading, empty, success and failure states | Must |
| F9 | On-demand company lookup through the FileSure API | Must |

| Area | Non-functional target |
| --- | --- |
| Accessibility | WCAG 2.1 AA; full keyboard use; status never shown by colour alone |
| Performance | p95 under 300 ms for 100 identifiers, excluding network and cold start |
| Responsive | Usable from 360 px width |
| Privacy | No identifiers stored or logged |
| Maintainability | Rules and code tables separate from routes; rule module coverage above 95% |
| Reliability | Format validation works when external sources are down |

## 3. CIN format

Example: `L17110MH1973PLC019786`

| Positions | Segment | Example | Rule | Confidence |
| --- | --- | --- | --- | --- |
| 1 | Listing status | L | `L` listed, `U` unlisted | Confirmed |
| 2–6 | Industry code | 17110 | 5 digits, NIC-based | Confirmed shape |
| 7–8 | State or ROC code | MH | 2 letters from allowlist | Disputed list |
| 9–12 | Incorporation year | 1973 | 4 digits, not in the future | Confirmed shape |
| 13–15 | Company class | PLC | 3 letters from allowlist | Mostly confirmed |
| 16–21 | Registration number | 019786 | 6 digits | Confirmed |

Shape for structure checks: `^[LU][0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}$`

**Class codes**

| Code | Label to show | Confidence |
| --- | --- | --- |
| PLC | Public limited company | Confirmed |
| PTC | Private limited company | Confirmed |
| OPC | One Person Company | Confirmed |
| NPL | Not-for-profit company (Section 8, formerly Section 25) | Confirmed |
| FTC | Subsidiary of a foreign company (private) | Confirmed |
| GOI | Central government company | Confirmed |
| SGC | State government company | Confirmed |
| ULL / ULT | Unlimited liability, public / private | Confirmed |
| GAP / GAT | Guarantee and Association, public / private | From your reference |
| FLC | Foreign Company, Public Limited | From your reference; one other source reads it differently |

**State codes, accepted (from your reference):** AN, AP, AR, AS, BR, CH, CT, DD, DL, DN, GA, GJ, HP, HR, JK, JH, KA, KL, LD, MP, MH, MN, ML, MZ, NL, OR, PB, PY, RJ, SK, TG, TN, TR, UP, UR, WB. DD, DN and OR are legacy codes and must stay accepted.

**Also seen elsewhere, not in your reference:** CG, LA, OD, TS, UK, UT, PN, TZ. Show a warning, not an error, until the audit settles them. OD, TS and UT are [reported as newer codes](https://www.falconebiz.com/blogs/cin-number-meaning-format-and-state-codes-explained.html), so rejecting them could fail real companies.

Your reference’s class list omits `OPC` (One Person Company). This plan keeps it. Each code entry stores its source, review date and whether it is official, historical or compatibility-only.

**Audit before release (Phase 2):** download the data.gov.in master data, extract every distinct value at positions 7–8 and 13–15, and record counts. Build the allowlists from that result. Until then, an unknown state or class code is an amber **warning**; after the audit it becomes an error.

**Limits to state in the UI**

- The CIN reflects what was encoded when it was issued. It can change when listing status, type, state or activity changes, so an old CIN may be superseded.
- Read the industry code against NIC-2008, never NIC-2025. Show a description only from a versioned NIC-2008 file, and say “unrecognized” for unmapped codes. Older CINs may follow earlier editions.
- Year floor of 1850 is an assumption to check in the audit. Judge “future” in India Standard Time.
- Registration number `000000` gets a warning, not an error, because no rule forbidding it was found.

Sources: [Vakilsearch](https://vakilsearch.com/article/cin-number/), [Taxaj](https://www.taxaj.com/learn/how-to-read-certificate-of-incorporation-cin-explained/), [Ofin Legal](https://ofinlegal.com/tools-calculators/cin-llpin-lookup/).

## 4. LLPIN format

Three letters, a hyphen, four digits, for example `AAB-1234`. **Confirmed** across [secondary sources](https://www.indiafilings.com/llp-registration/registration-number); no MCA specification was located.

Canonical shape: `^[A-Z]{3}-[0-9]{4}$`

| Input | Handling |
| --- | --- |
| `aab-1234` | Uppercase, valid, note “normalized” |
| `AAB1234` | Insert hyphen, valid, note it |
| `AAB – 1234` (spaces, en or em dash) | Normalize, valid, note it |
| `AAB/1234`, `AAB_1234` | Invalid separator |
| `AA-1234` | Invalid letter section |
| `AAB-12A4` | Invalid numeric section |

An LLPIN encodes no state, year or type. It identifies the entity as an LLP and nothing more. Do not restrict prefixes to a range: numbers are issued in sequence and the range grows.

## 5. Data sources

| Source | Gives | Access | Bulk | Limits |
| --- | --- | --- | --- | --- |
| MCA V3 master data | Current official record, companies and LLPs | Web portal with captcha; sources disagree on whether login is required | No | Do not scrape or bypass captcha |
| [data.gov.in company master data](https://github.com/retiredbatmanforsale/mca-company-lookup-poc) | Name, status, class, capital, registration date, address, NIC code | Free API key | Page through or download | Periodic snapshot; exact-match filters |
| Commercial providers | Wider and fresher data, varies | Paid key | Often | Cost, terms, provenance must be checked |

Third-party reports give resource ID `4dbe5667-7b6b-41d7-82af-211562424d9a`, about 3.7 million companies, and a last update of 13 October 2026. I did not query data.gov.in directly, so confirm all of this with your own key. The data is under the Government Open Data License – India; show attribution.

**Unknown:** whether that dataset contains LLPs, how often it really refreshes, its rate limits, and the terms of any MCA partner API.

### FileSure API: the chosen company source

FastAPI calls FileSure for company records. data.gov.in is used only for the state and class code audit. Details come from the [FileSure API home page](https://api.filesure.in/); the quickstart page itself could not be read.

| Item | What the page says |
| --- | --- |
| Endpoint | `GET https://api.filesure.in/v1/companies/{id}` with optional `idType` of `cin`, `llpin` or `fcin` |
| Auth | `x-api-key` header in the reference; a sample elsewhere uses `Authorization: Bearer`. Confirm with a test call |
| Returns | Company name, status, type, class, incorporation date, capital, addresses, directors, charges; `{data, meta}` or `{error, meta}` |
| Test keys | `fsk_test_…`, free, work only on a fixed list of sample identifiers |
| Live keys | `fsk_live_…`, listed at ₹5 per successful call from a prepaid wallet; 18% GST on recharges |
| Errors | 400, 401, 402 (no balance), 403, 404; rate limits apply but thresholds are unpublished |
| Terms | Use inside your app is allowed; republishing raw responses in bulk is not |

**Design rules**

- Lookup runs only when the user clicks “Fetch company details” on a valid result. Bulk validation never triggers it, since 100 live lookups would list at ₹500.
- The key stays in the backend. Build with a test key. Do not expose a live key on a public, anonymous endpoint without a login or a strict daily spend cap.
- Show only name, status, class, incorporation date, registered address and capital. Label them “From FileSure” with the fetch time.
- Do not call the paid unlock or update endpoints.
- Cache found records for 24 hours. A 404 means “no record returned”, not “not registered”. A 402 or 429 means the source is unavailable.

**Sandbox samples.** A [public project using the API](https://github.com/KaartikeyKusshwaha/filesure-cin-checker) reports that `GET /v1/sandbox` lists the identifiers a test key accepts, including these. Confirm them with your own key.

| Identifier | Record reported |
| --- | --- |
| `L74110KA2013PLC096530` | Swiggy Limited |
| `U74999HR2015FTC056386` | Cars24 Services Private Limited |
| `ACK-2998` | Sugee Twenty Seven Developers LLP |

An identifier outside the sandbox list should show “not available with a test key”, never “not registered”. Field names differ between FileSure’s samples (`paidupCapital` and `paidUpCapital`, `companyStatus` and `llpStatus`), so read both.

**What can be known from where**

| Level | CIN | LLPIN | External data needed |
| --- | --- | --- | --- |
| Format validation | Yes | Yes | No |
| Structural decoding | Listing flag, industry code, state, year, class, number | Entity type only | No |
| Record verification | Name, registration date, address | From FileSure; fields to be confirmed | Yes |
| Current status | As of the source date only | From FileSure; fields to be confirmed | Yes |

**Verification states** the API returns: `NOT_CHECKED`, `RECORD_FOUND`, `RECORD_NOT_FOUND`, `PARTIAL`, `SOURCE_UNAVAILABLE`. “Not found” must never be worded as “not registered”, since the provider’s copy may be incomplete.

## 6. System architecture

```
Browser (static Next.js app)
   │ HTTPS, JSON
   ▼
FastAPI
   ├─ normalize → detect → validate → decode   (pure Python, no I/O)
   └─ verification provider interface
         ├─ NullProvider        (no key set)
         └─ FileSureProvider    (v1, cache + timeout)
```

The validation core never imports the provider. A provider can fail or be replaced without changing any validation result.

**Major decisions**

| Proposal | Why | Alternative | Trade-off | When |
| --- | --- | --- | --- | --- |
| Stateless, no database | Nothing needs saving | PostgreSQL | Simpler and private; no history | v1 |
| Rules only in Python | One source of truth | Also validate in JavaScript | No rule drift; needs a request | v1 |
| Next.js static export | Cheap hosting, good SEO | Plain React with Vite, or Next server | No server features; Vite would be lighter | v1 |
| Provider interface | Source may change | Call FileSure in the route | Slightly more code; easy to swap and mock | v1 |
| Code tables as data files | Updates without logic edits | Constants in code | Needs load-time checks | v1 |
| POST for validation | Keeps identifiers out of URL logs | GET | Not linkable | v1 |
| Client-side CSV | No file storage | Server export | Limited to loaded results, which is enough | v1 |
| In-memory cache for lookups | Spares the source | Redis or SQLite | Lost on restart; fine for one instance | v1 |

Add a database only for accounts, saved history, or a locally imported master data copy. For the last, start with SQLite; move to PostgreSQL if several instances must share it.

## 7. Frontend architecture

- **Rendering:** static export, one checker route plus methodology and privacy pages.
- **State:** React `useReducer` holding input, request status, results, filter, query and selected row. No state library.
- **Data access:** one `apiClient` module with timeout and error mapping.
- **Pure utilities:** line splitting, CSV building, clipboard formatting, filtering. These are easy to unit test.
- **Privacy:** no identifiers in localStorage, URLs or analytics.
- **Request states:** idle, empty-input, loading, success, partial (verification failed), failure with retry. A failure never clears the typed input.

## 8. Backend architecture

| Module | Responsibility | Depends on |
| --- | --- | --- |
| `core/normalize` | Trim, uppercase, strip invisible characters, record changes | none |
| `core/detect` | Classify CIN, LLPIN, unknown | normalize |
| `core/cin_validator` | CIN rules, returns issue list | mappings |
| `core/cin_decoder` | Segments to labelled fields | mappings |
| `core/llpin_validator` | LLPIN rules, independent of CIN | none |
| `core/llpin_decoder` | Letter and number sections, entity type | none |
| `mappings/states`, `classes`, `industry` | Versioned data with source and confidence | data files |
| `providers/base`, `filesure` | External lookup | settings, HTTP client |
| `services/check_service` | Runs the pipeline, counts, duplicates | core, providers |
| `api/routes` | HTTP only | services, schemas |
| `api/schemas` | Pydantic request and response models | none |
| `errors`, `logging` | Error envelope, redacted structured logs | none |

## 9. API specification

Base path `/api/v1`. All bodies are JSON. Invalid identifiers are normal results and return 200. HTTP errors mean the request itself failed.

| Endpoint | Request | Success | Errors |
| --- | --- | --- | --- |
| `POST /validate` | `{"identifier": string}` | One result | 413, 422, 429, 500 |
| `POST /validate/bulk` | `{"identifiers": string[]}` | Summary and results in input order | 413, 422, 429, 500 |
| `POST /lookup` (on demand) | `{"identifier": string}` | Result with verification block | 413, 422, 429, 500, 501 if disabled |
| `GET /health` | none | `{"status":"ok","version":"1.0.0"}` | 503 |

**Behaviour**

- Single: an empty string returns a result with `EMPTY_INPUT`, not an HTTP error.
- Bulk: 1 to 100 items (`MAX_BULK_ITEMS`). Over the limit returns 422 `TOO_MANY_ITEMS`; nothing is truncated. The UI drops blank lines but keeps original line numbers. A blank item sent directly to the API gets `EMPTY_INPUT`.
- Each item is at most 64 characters; longer ones return an item-level `TOO_LONG`. The body limit is 32 KB.
- One item's failure is caught and reported as `INTERNAL_ITEM_ERROR` without stopping the rest.
- Lookup: format-invalid input is never sent to the provider. A source failure still returns 200 with `SOURCE_UNAVAILABLE`.

## 10. Data models and response schemas

Every response uses the same envelope.

```json
{
  "success": true,
  "data": {
    "summary": {"total": 1, "valid": 1, "invalid": 0, "duplicates": 0},
    "results": [{
      "line": 1,
      "original": "l17110mh1973plc019786",
      "normalized": "L17110MH1973PLC019786",
      "type": "CIN",
      "entity_type": "Company",
      "is_valid": true,
      "decoded": {
        "listing_status": {"code": "L", "label": "Listed"},
        "industry_code": "17110",
        "state": {"code": "MH", "label": "Maharashtra"},
        "year": 1973,
        "company_class": {"code": "PLC", "label": "Public limited company"},
        "registration_number": "019786"
      },
      "errors": [],
      "warnings": [],
      "notices": [{"code": "UPPERCASED", "message": "Converted to uppercase."}],
      "duplicate_of": null,
      "verification": {"status": "NOT_CHECKED", "source": null, "as_of": null}
    }]
  },
  "error": null,
  "meta": {"request_id": "…", "rules_version": "2026.12"}
}
```

On request failure: `success: false`, `data: null`, `error: {code, message}`.

**Models:** `Issue {code, segment, message, expected, received}`, `Segment {code, label}`, `CinDetails`, `LlpinDetails {letters, number}`, `Verification {status, source, as_of, record}`, `Result`, `Summary`. When `is_valid` is false, `decoded` is `null`.

## 11. UI and UX design specification

**What I could observe on [filesure.in](https://www.filesure.in/)** (page text only): a short navigation with a primary "Get Started" action; a large plain headline and short subtitle; a "Search for" toggle above one search field; example chips under it; dense factual tables that have a card version; source links beside values; a text-heavy footer with a disclaimer.

**Principles to borrow:** search first, evidence beside each value, data density with clear hierarchy, plain language. Do not copy the logo, images, wording or layout pixel for pixel.

**Design tokens.** The font and the first three colours are the FileSure values you supplied. The rest are proposals.

| Token | Value | Use |
| --- | --- | --- |
| Font | Geist; Geist Mono for identifiers (load with `next/font`) | All text |
| `background` | `#FFFFFF` | Page and cards |
| `brand` | `#A860B9` | Accents, focus ring, large elements |
| `ink` | `#192839` | Headings and body text |
| `brand-strong` | `#9A52AB` | Button fill with white text; `#A860B9` is about 4.2:1, just under the 4.5:1 needed for small text |
| Muted text / surface / border | `#4B5563` / `#F7F8FA` / `#E5E7EB` | Secondary |
| Valid / invalid / amber / neutral | `#15803D` / `#B91C1C` / `#B45309` / `#6B7280` | Status only |
| Type scale | Tailwind text-sm, base, lg, xl, 2xl, 4xl; weights 400, 500, 600 |  |
| Radius / shadow / spacing | rounded-md / menus only / Tailwind 4 px scale, page width max-w-6xl |  |

**Status meaning**

- Green "Format valid": passed structural rules. It never says "Verified".
- Red "Invalid": at least one error.
- Amber: warnings, partial verification or unavailable source.
- Neutral "Not applicable": for example, state on an LLPIN.

Each badge has an icon and text. Verification appears as a separate badge, such as "Structurally decoded, not MCA-verified".

## 12. Pages and components

| Page | Sections |
| --- | --- |
| `/` | Nav, heading, input panel, supported identifiers, results, how it works, footer |
| `/methodology` | Rules, confidence levels, sources, rules version |
| `/privacy` | What is sent, logged and stored; disclaimer |

| Component | Job and states |
| --- | --- |
| `NavBar`, `Footer` | Links; footer covers about, method, sources, disclaimer, privacy |
| `IdentifierInput` | One textarea for single and bulk, line count, limit warning, Validate, Clear, examples. Ctrl+Enter submits |
| `SummaryBar` | Total, valid, invalid, duplicates |
| `FilterBar` | All / valid / invalid, search by identifier, state or class |
| `ResultsTable`, `ResultCard` | Table on desktop, cards below 768 px |
| `StatusBadge`, `VerificationBadge` | Icon plus label |
| `ErrorDetails` | Expandable: what is wrong, expected, received, how to fix |
| `DetailPanel` | Side panel on desktop, full screen on mobile; focus trapped |
| `CinBreakdown` | Six labelled blocks; stacks vertically on mobile |
| `LlpinBreakdown` | Letters, hyphen, number, with a note that nothing else is encoded |
| `ExportActions` | Copy one, copy all, CSV |
| `StateViews` | Empty, loading skeleton, failure with retry |

CSV exports the rows currently shown and says so on the button, for example "Export 12 results".

`CompanyDetails` sits in the detail panel. It holds the “Fetch company details” button and shows loading, found, no record and source unavailable states.

## 13. Backend folder structure

```
backend/
  app/
    main.py  config.py  errors.py  logging.py
    api/        routes_validate.py  routes_health.py  schemas.py
    services/   check_service.py
    core/       normalize.py  detect.py  cin_validator.py  cin_decoder.py
                llpin_validator.py  llpin_decoder.py  issues.py
    mappings/   loader.py  states.json  classes.json  industry.json
    providers/  base.py  null.py  filesure.py
  tests/        unit/  integration/  data/cases.csv
  scripts/      audit_codes.py
  requirements.txt  .env.example  Dockerfile
```

## 14. Frontend folder structure

```
frontend/
  app/          layout.js  page.js  methodology/page.js  privacy/page.js  globals.css
  components/   layout/  input/  results/  detail/  ui/
  hooks/        useValidation.js
  lib/          apiClient.js  parseInput.js  csv.js  clipboard.js  filters.js
  tests/        unit/  components/  e2e/
  next.config.js  package.json  .env.example
```

## 15. Validation and error handling

**Order of work**

1. Keep the original. Trim, remove zero-width characters and whitespace inside the value, uppercase, and record each change as a notice.
2. Detect. **CIN-like:** starts with L or U followed by a digit, or is 17 to 25 characters. **LLPIN-like:** 10 characters or fewer, and either contains a dash or starts with two or three letters then a digit. Otherwise unknown.
3. CIN: if the length is not 21, report length (and any non-alphanumeric characters) and stop, since positions cannot be trusted. If it is 21, check every segment and collect all errors.
4. LLPIN: check separator, letter section and number section, and collect all errors.
5. Decode only if there are no errors.

**Error codes:** `EMPTY_INPUT`, `TOO_LONG`, `UNSUPPORTED_FORMAT`, `CIN_LENGTH`, `CIN_CHARACTERS`, `CIN_LISTING_STATUS`, `CIN_INDUSTRY_CODE`, `CIN_STATE_CODE`, `CIN_YEAR`, `CIN_FUTURE_YEAR`, `CIN_CLASS`, `CIN_REG_NUMBER`, `LLPIN_SEPARATOR`, `LLPIN_LETTERS`, `LLPIN_DIGITS`.

Report one error per segment, the most specific one. Messages name the position, for example "Positions 7–8: ZZ is not a recognised state code."

| Edge case | Handling |
| --- | --- |
| Empty form | Inline message; no request |
| Outer spaces, lowercase | Normalize and show a notice |
| Duplicates (after normalizing) | Keep each row, mark "duplicate of line N", count each |
| Mixed CIN and LLPIN | Detect per line |
| Unicode look-alikes, symbols | Invalid characters; do not silently convert letters |
| O typed for 0 | Report the segment error and suggest checking; never auto-correct |
| Future year | `CIN_FUTURE_YEAR` |
| FCRN, FLLPIN, PAN, GSTIN | `UNSUPPORTED_FORMAT` with the supported types listed |
| Over the line limit | Block submit and show the count |
| Lookup timeout (5 s) | One retry, then `SOURCE_UNAVAILABLE` |
| Source rate limit | Back off; mark unavailable |
| Missing fields in a record | `PARTIAL`; show only what arrived |
| Unexpected response | Treat as unavailable; log the shape, not the identifier |
| Record disagrees with decoded value | Show both and label each source |
| Your API returns 429 | Show retry time; keep input |

## 16. Testing strategy

| Layer | Tool | Covers |
| --- | --- | --- |
| Unit | pytest, parametrized | Every rule, mappings, detection |
| API | pytest with FastAPI TestClient | Schemas, limits, status codes, mocked provider |
| Frontend unit and component | Vitest, React Testing Library | Parsing, CSV, filters, states |
| End to end | Playwright | Paste, validate, filter, export, mobile width |
| Accessibility | axe and manual keyboard pass | Contrast, focus, labels |

**Sample cases.** Test values are for structure only and may or may not be registered.

| Input | Expected |
| --- | --- |
| `L17110MH1973PLC019786` | Valid CIN: listed, MH, 1973, PLC, 019786 |
| `u72900ka2020ptc123456` | Valid, with trim and uppercase notices |
| `U72900KA2020PTC12345` | `CIN_LENGTH` only (20 characters) |
| `X72900KA2020PTC123456` | `CIN_LISTING_STATUS` |
| `U7290AKA2020PTC123456` | `CIN_INDUSTRY_CODE` |
| `U72900ZZ2099ABC123456` | State, future year and class issues together (state and class are warnings before the audit) |
| `AAA-1234` | Valid LLPIN shape |
| `aaa1234` | Valid, normalized to `AAA-1234` |
| `AA-1234` | `LLPIN_LETTERS` |
| `AAA-12A4` | `LLPIN_DIGITS` |
| `INVALID123` | `UNSUPPORTED_FORMAT` |
| empty string | `EMPTY_INPUT` |
| 101 items | 422 `TOO_MANY_ITEMS` |

The four-line example in your brief should give total 4, valid 3, invalid 1.

`U74999HR2015FTC056386` from your reference should parse as unlisted, HR, 2015, FTC, 056386. FileSure’s docs use it as a sandbox sample, so try it with your test key.

**Accuracy testing.** Draw a sample stratified by state, class and decade from the data.gov.in data. Run every CIN through the validator: any rejection is a rule bug until proven otherwise. Compare decoded state, year, class and listing flag with the record fields, and log mismatches. Spot-check 20 to 30 by hand on the MCA portal, including LLPINs.

## 17. Security and performance

| Concern | Measure |
| --- | --- |
| Input | Pydantic types and length limits; anchored regexes with fixed lengths; render as text only, never as HTML |
| CSV injection | Prefix an apostrophe to cells starting with `=`, `+`, `-`, `@`, tab or carriage return; quote all fields |
| Request size | 32 KB body limit at app or proxy; 100 items per request |
| Rate limiting | Start at 30 requests per minute per IP, in memory. Move to a shared store if you run several instances |
| Proxy IPs | Trust forwarded headers only from your host’s proxy |
| CORS | Exact frontend origins; only GET and POST; no credentials. CORS is not abuse protection |
| Errors | Stable codes and a request ID; no stack traces or provider messages |
| Secrets | API key only in backend environment variables; never in the frontend; rotate if exposed |
| Logs | Request ID, route, status, latency, item count, error-code counts. No identifiers. Never log outbound request headers, which carry the FileSure key |
| Lookups | Fixed provider host, 5 s timeout, one retry, concurrency cap of 5, circuit breaker after repeated failures |
| Caching | 24-hour in-memory TTL for found records, shorter for not found; always show the source date |
| Dependencies | Pinned versions and automated vulnerability checks |

**Performance.** Validation is CPU-light, so process a batch in one pass. Load mappings once at startup. Bulk results come from validation alone. Company lookups run separately when clicked, so a slow source never delays them.

## 18. Deployment

| Part | Suggested | Alternatives | Note |
| --- | --- | --- | --- |
| Static frontend | Vercel or Cloudflare Pages | Netlify, GitHub Pages | Check security header support |
| FastAPI | Render or Railway, from a Dockerfile | Google Cloud Run, Fly.io | Check current pricing and cold-start behaviour |

| Variable | Where | Example |
| --- | --- | --- |
| `ALLOWED_ORIGINS` | Backend | Your frontend URL |
| `MAX_BULK_ITEMS` | Backend | 100 |
| `RATE_LIMIT` | Backend | 30/minute |
| `VERIFICATION_PROVIDER` | Backend | `null` or `filesure` |
| `FILESURE_API_KEY` | Backend secret | test key first |
| `LOG_LEVEL` | Backend | INFO |
| `NEXT_PUBLIC_API_BASE_URL` | Frontend, public | Your API URL |

**Release path:** pull request, then CI (lint, tests, build), then preview, then production. Commit an `.env.example`, never `.env`. Production needs HTTPS, security headers (CSP, `nosniff`, referrer policy), a health check, uptime alerts and a known rollback step.

The code audit script reads `DATA_GOV_IN_API_KEY` from your local environment. Production does not need it.

## 19. Milestones and dependencies

| ID | Phase and tasks | Depends on |
| --- | --- | --- |
| M1 | **Requirements:** confirm scope and input limit (stack is set) | none |
| M2 | **Format research:** read official MCA material, get FileSure test key and data.gov.in key, inspect fields and LLP coverage | M1 |
| M3 | **Rules:** run code audit, version mappings, write test cases before logic | M2 |
| M4 | **Backend:** core modules, then services, then API and limits | M3 |
| M5 | **Frontend:** tokens and components against mock JSON | M1; schemas from section 10 |
| M6 | **Integration:** connect, error states, CSV, detail view | M4, M5 |
| M7 | **Testing and accuracy:** end to end, accessibility, sample audit | M6 |
| M8 | **Hardening:** limits, headers, logging review, performance check | M6 |
| M9 | **Deploy and document:** CI, hosting, README, methodology page | M7, M8 |
| M6b | **Record lookup:** provider, cache, verification UI | M4, M5 |

M4 and M5 can run in parallel once the response schema is fixed.

**What to do first:** M1, then get the data.gov.in key and run the code audit. It settles the largest unknowns before any rule is written.

## 20. Definition of Done

| Phase | Done when |
| --- | --- |
| 1. Requirements | Stack confirmed; scope and limits written; out-of-scope list agreed |
| 2. Format research | Each rule has a source and confidence label; unknowns listed |
| 3. Rules and decoding | Audit complete; every code is error or warning by decision; test cases written |
| 4. Backend | All endpoints match section 9; tests pass; rule coverage above 95% |
| 5. UI and frontend | Tokens applied; all states built; works at 360 px and by keyboard |
| 6. Integration | Four-line example works end to end; API failure keeps input and allows retry |
| 7. Testing and accuracy | No unexplained rejections in the audit sample; no critical accessibility issues |
| 8. Security and performance | Limits tested; logs contain no identifiers; p95 target met |
| 9. Deployment | Production live over HTTPS; rollback tried once; README lets a new developer run it |

## Open items before coding

- [ ] Find official MCA material for CIN and LLPIN structure
- [ ] Get a FileSure test key; confirm the auth header, response fields, LLP responses and price per call
