# HarleyColonies — Tests

## Layout

Single language, so the tests sit idiomatically beside the package they
cover rather than in a repo-root `tests/`:

```text
bin/
    mpmanager/          the package under test
    tests/
        conftest.py     shared fixtures
        test_*.py       one module per area
```

Areas covered: `cli`, `commands`, `data`, `integration`, `metadata`,
`packwiz`, `side_command`, `sync`, `toml_updates`, `validation`, `wiki`,
`wiki_clear`.

## Running

```bash
cd bin
python3 -m venv venv && venv/bin/pip install -r requirements.txt
venv/bin/python -m pytest tests/ -q
```

`bin/venv/` is gitignored. CI installs `bin/requirements.txt` and runs the
same command.

There is no `pytest.ini` / `[tool.pytest]` section — pytest runs on defaults,
which is why the commands above `cd bin` first (so `mpmanager` imports).

## Fixtures

`conftest.py` provides `temp_repo`, an **autouse** fixture: it builds a
throwaway repo tree under `tmp_path` and points the code at it, so no test
touches real repository files. Because it is autouse, every test gets it
whether or not it asks — meaning a change to that fixture's layout affects
the entire suite at once.

## Status: green, not yet a required check

The suite passes in full, file by file, and test by test, in any order.
The `tests` CI job runs on pull requests and on pushes to `master`.

The schema the tests assert is the current one:

- the store is `moddata/mods.yaml`, and the `temp_repo` fixture builds it
  there;
- side is a **metadata tag** (`metadata.tags` holds one of `client`,
  `server`, `both`), never a top-level `side` key and never version-specific
  metadata;
- modpack membership is **per-modpack state** in
  `moddata/<pack>/mods.yaml` (`{mods: {slug: {status, reason?}}}`), read
  through `data.load_modpack_state`, `data.get_modpack_list` and
  `data.list_modpacks_with_mod` — not a `modpacks` key in the mod entry.

Two isolation rules the suite depends on:

- **Stub a real module only through `monkeypatch` or `patch`**, never by
  assigning to its attribute. A plain assignment outlives the test and leaks
  into every later one.
- **Name the parameters a `@patch` decorator injects** (`mock_packwiz`,
  …) ahead of the fixtures. The decorator fills the leading positional
  parameters, so a fixture named first receives the mock instead.

Consequences to respect:

- **pytest is not yet a required check** on the `master` ruleset. Promoting
  it is the closing step of the fixture-repair issue, taken once the job is
  green on `master`.
- `test_packwiz.py`, `test_sync.py` and `test_toml_updates.py` cover code due
  to be retired with the move to packwiz-native tooling; they go with it.

## The bar

Per the global `testing.md`: cover success and failure paths, and each bug
fix lands a regression test that fails before the fix. New tests should use
the current `moddata/` schema described above.
