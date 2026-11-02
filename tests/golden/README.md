# Golden cases

One YAML file per human observation, named after its id (`G0001.yml`, `G0002.yml` and so on), checked against `schemas/golden_case.schema.json` and run by `python tools/golden.py` (and by `make test`). A failing case fails the build. How to record one: docs/HUMAN_VERIFICATION.md.

There are no cases yet. Synthetic cases that test the runner itself live in `tests/fixtures/golden/` and are never counted here.
