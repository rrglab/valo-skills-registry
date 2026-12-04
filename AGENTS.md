# Agent entry point — valo-skills-registry

`src/` records and resolves declared skills; `examples/demo.py` shows exact capability lookups. Read [README.md](README.md) for project scope.

## Verify locally

Use Python 3.11+ from a clean checkout. Run only the fixture commands below; report the exact revision, results and any skips.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
python examples/demo.py
```

## Boundaries

A missing or unsupported constraint is a gap, not permission to broaden the request. Metadata fingerprints are not a proof of source integrity, reviewer identity, fresh authorization, or a successful execution.
