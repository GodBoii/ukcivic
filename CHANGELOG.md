# Changelog

## 0.1.0 (unreleased)

First release.

- `Client.profile(postcode)` joins postcodes.io, the UK Parliament Members API, Democracy Club and WhatDoTheyKnow
- `area`, `areas` (bulk, chunked to 100), `mp`, `ballots`, `foi_body`
- Offline postcode validation and normalisation
- Retries with backoff, TTL cache, API keys scrubbed from errors
- `ukcivic` command line tool with text and `--json` output
- Zero runtime dependencies, Python 3.10+
