# VALO Skills Registry — portable skill metadata

Describe skills, resolve exact declared capabilities and fingerprint behavior-changing metadata. The registry is a caller-supplied catalog; it does not fetch, install, execute or authorize skills.

## Quick start

```sh
git clone https://github.com/rrglab/valo-skills-registry.git
cd valo-skills-registry
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
python examples/demo.py
```

Python 3.11+. No runtime dependencies. The advisory check concerns declared metadata only; it does not verify source integrity, reviewer identity, actual validation evidence or fresh authorization. Requests with unsupported constraints are reported as gaps rather than silently broadened. AI agents: start with [AGENTS.md](AGENTS.md). MIT.
