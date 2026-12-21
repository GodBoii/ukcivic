# Contributing to ukcivic

Thanks for helping. Civic data only stays useful if people keep fixing it.

## Setup

```console
git clone https://github.com/pirateboy69/ukcivic
cd ukcivic
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check src tests && ruff format --check src tests
```

## Ground rules

- **No network in tests.** Use the `transport` fixture in `tests/conftest.py`, and add a trimmed real response to `tests/fixtures/` with a `_note` saying where it came from.
- **No new runtime dependencies** without an issue first. The zero-dependency install is a feature.
- **Parsers are pure functions.** Put response parsing in `parse_*` functions in `sources.py` so they can be tested on fixtures directly.
- **Fail soft in `profile()`.** A new source should add its error to `profile.errors`, not raise.
- **Be kind to upstreams.** Don't add features that hammer a free API. Use bulk endpoints where they exist.

## Adding a new data source

1. Add an adapter class in `sources.py` with a `name` attribute and a `parse_*` function.
2. Add a model in `models.py` if needed.
3. Wire it into `Client.profile()` with try/except into `profile.errors`.
4. Add fixtures and tests, including the outage path.
5. Add a row to the sources table in the README.

## Pull requests

Keep PRs focused. Say what you changed and how you tested it. If AI tools helped, that's fine, but you're responsible for understanding and testing every line.

## Conduct

Be respectful. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). This is a non-partisan project: no party or candidate gets special treatment in code, data or docs.
