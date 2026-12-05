# Contributing to hostfully-python

Thanks for helping improve this unofficial Hostfully API client. Bug reports,
fixes, documentation and tests are all welcome.

Please follow the [code of conduct](CODE_OF_CONDUCT.md). Report security
problems privately, as described in [SECURITY.md](SECURITY.md), never in a
public issue.

## Development setup

Python 3.10 or later is required.

```bash
git clone https://github.com/chinmayadas/hostfully-python.git
cd hostfully-python
python -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
```

## Running the checks

These are the same checks CI runs on every pull request:

```bash
pytest
```

```bash
python tools/generate.py --check
```

`pytest` runs the offline suite, including a compliance test for every
operation in `spec/`. No credentials or network access are needed.

## How the code is organised

- `spec/`: Hostfully's OpenAPI definitions, one file per API version.
- `tools/generate.py`: generates `src/hostfully/models/v3_x.py` and
  `src/hostfully/resources/v3_x.py` from `spec/`.
- Everything else in `src/hostfully/` is written by hand: the clients,
  configuration, authentication, transport, errors and version registry.

**Never edit the generated files by hand.** To change them, change the
generator (naming rules are at the top of `tools/generate.py`) and run:

```bash
python tools/generate.py
```

To pick up changes in Hostfully's documentation, refresh the specs with
`python tools/fetch_specs.py`, then regenerate and run the tests.

## Live sandbox tests (optional)

`tests/live/` runs against the real Hostfully **sandbox**. It is skipped
unless you opt in, and it only runs in sandbox mode, without a `base_url`
override, against the sandbox host. See the README
for the environment variables. Never commit your `.env` file or any
credentials; `.gitignore` already excludes `.env`.

## Making a change

1. Fork the repository and create a branch from `main`.
2. Keep each pull request focused on one change, with tests for new
   behaviour or bug fixes.
3. Update the README and `CHANGELOG.md` when you change behaviour that users
   will notice.
4. Make sure `pytest` and `python tools/generate.py --check` pass.
5. Open a pull request and fill in the template.

`main` is protected: every change goes through a pull request, and all CI
checks (tests on Python 3.10-3.13 and the package build) must pass before it
can merge.

## Reporting bugs and requesting features

Use the issue forms. For bugs, include the SDK version, the Hostfully API
version, a minimal code example and the full error. Remove API keys, access
tokens and guest data first. Problems with the Hostfully API itself, rather
than this client, should go to Hostfully at api@hostfully.com.

## Releases

Maintainers publish releases through GitHub Actions; see [RELEASING.md](RELEASING.md).

## License

By contributing, you agree that your contributions are licensed under the
project's [MIT License](LICENSE).
