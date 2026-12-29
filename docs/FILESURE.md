# FileSure sandbox integration

The provider uses `x-api-key` and accepts only `fsk_test_` keys. Configure the key in `Backend/.env` and set `VERIFICATION_PROVIDER=filesure`, or omit the provider setting to select FileSure when a key is present. A missing or disabled provider returns HTTP 501 on a valid lookup.

`POST /api/v1/lookup` takes `{"identifier":"…"}`. It validates the format first, fetches the sandbox list, and requests details only for a listed identifier. Validation and bulk validation never contact FileSure. Each request has a five-second timeout and one retry for transport failures. There is no lookup cache.

The observed detail responses nest the selected fields under `data.masterData.commonData` and `data.masterData.companyData`. The provider returns only name, status, class, incorporation date, registered address and capital. It includes the source update time and fetch time when available. A missing field produces `PARTIAL`. A detail 404 produces `RECORD_NOT_FOUND`. An identifier outside the sandbox produces `SOURCE_UNAVAILABLE` with reason `TEST_KEY_SCOPE`.

The sampled CIN was linked through `cinHistory` to a different current CIN. The response marks this with `HISTORICAL_IDENTIFIER` so the caller can explain the distinction. The sampled LLP lacked a company class and therefore returned `PARTIAL`.

The fixtures in `Backend/tests/data/filesure` preserve the relevant response shapes with synthetic values. Names, identifiers, addresses, timestamps and amounts were replaced. Director and charge entries were removed, and the sandbox list was reduced to two synthetic entries. Tests use an in-process HTTP transport and never contact FileSure.
