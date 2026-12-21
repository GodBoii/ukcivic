# Roadmap and starter issues

Each item below is written so it can be copied straight into a GitHub issue. Items marked **good first issue** are small and well scoped.

## Good first issues

1. **Add `--bulk FILE` to the CLI.** Read postcodes from a CSV or text file, call `Client.areas()`, write a CSV with constituency, council and ward columns. Tests with a temp file.
2. **Expose outward-code lookup.** postcodes.io has `GET /outcodes/:outcode`. Add `Client.outcode("SW1A")` returning the constituencies and councils that overlap it.
3. **Terminated postcodes.** postcodes.io returns a `terminated` object on 404 for retired postcodes. Raise a `TerminatedPostcode(NotFound)` with the termination date instead of a plain NotFound.
4. **MP contact details.** Members API has `/api/Members/{id}/Contact`. Add email and constituency office to `MP` behind an opt-in flag.
5. **Scottish and Welsh constituencies.** Surface `scottish_parliamentary_constituency` and `senedd_constituency` from postcodes.io on `Area`.
6. **`__repr__` for `CivicProfile`.** Short one-line summary so it prints nicely in notebooks.

## Bigger pieces

7. **Councillors by ward.** No single national API exists. Start with a pluggable adapter interface and one council that publishes ModernGov data, then document how to add more.
8. **Schools by postcode.** Use the Department for Education's Get Information About Schools open data. Needs a design for caching a large CSV locally.
9. **Devolved representatives.** MSs (Senedd), MSPs (Holyrood) and MLAs (Stormont).
10. **Async client.** `AsyncClient` with the same surface, using an optional `httpx` extra so the core stays dependency-free.
11. **Election results.** Democracy Club's candidates data includes past results. Add `Client.results(constituency)`.
12. **npm port.** A TypeScript version for front-end civic apps, sharing the same fixtures.
