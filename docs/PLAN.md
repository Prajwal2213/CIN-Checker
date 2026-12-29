# Project plan

The blueprint in `docs/Blueprint.md` defines the intended product. The user's instructions take precedence where they differ. Work stops after each phase for review.

## Phases

1. Set up the Python and JavaScript projects, dependency manifests, static export, and test runners. Verify both app shells.
2. Implement normalization, detection, independent CIN and LLPIN validation, decoding, and versioned mappings. Add parametrized tests.
3. Add the FastAPI schemas, service, routes and request limits. Test the API without external calls.
4. With the supplied test key, inspect the sandbox list and one company and LLP sample before defining provider response models. Save sanitized fixtures and test against them.
5. Build the accessible checker, result and detail views, methodology and privacy pages against the API.
6. Test the end-to-end flows, accessibility, limits, privacy behavior and performance. Security-focused testing is subject to the assistant's operating restrictions.
7. Document clean-clone setup and deployment, and add deployment configuration.

## Gaps and decisions

- The initial folder listing contained only the blueprint. `backend/.env` was present at the final setup check. Its contents were not inspected and the test key has not been confirmed. No provider calls were made in phase 1.
- No NIC-2008 file was supplied. Decode the industry code as its five-digit value only.
- The blueprint proposes making unknown state and class codes errors after an audit. The user's rule keeps correctly shaped unknown codes as warnings. Accepted codes, including OPC, remain accepted.
- No data.gov.in key or audit dataset was supplied. The proposed master-data accuracy audit remains unperformed. The blueprint does not establish an authoritative MCA format specification.
- The blueprint proposes a 24-hour lookup cache. The user approved omitting it.
- The user approved the 1850 year floor and India Standard Time for the current year.
- The approved four-line example is covered by `backend/tests/unit/test_samples.py` and should also be checked end to end.
- Ordinary input and bulk limit tests remain planned. The user will need to perform security-focused checks of rate limiting, CSV formula escaping, CORS, identifier logging and frontend key exposure.
