# Changelog

All notable changes to this repo are listed here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions
follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
Breaking changes to outputs or schemas happen only in major versions.

## [Unreleased]

### Added

- Shared tools in `tools/`: claims checker, console example runner, schema
  validator, data dictionary generator, canonical JSON writer, polite HTTP
  client, one-issue-per-failure GitHub issue tool, static site offline check,
  social preview renderer, keepalive and ship check.
- Makefile targets `verify`, `claims`, `examples`, `test`, `lint` and
  `ship-check`.
- CI and keepalive workflows with third-party actions pinned to commit SHAs.
- "Report a wrong value" issue form.
- Documentation skeletons, LICENSE, NOTICE, CITATION.cff, CONTRIBUTING.md and
  ROADMAP.md.
- Milestone M1 (contracts): JSON Schemas for threat profiles, unit profiles,
  lineup results, model weights, golden cases, the benchmark and provenance,
  written by `tools/gen_schemas.py`; bc-checklist's owned.json schema vendored.
- A hash-checked loader for bc-dataset's stage tables and the
  `bc-counters check-inputs` and `check-owned` commands.
- A small real fixture cut byte for byte from bc-dataset en 14.7.0, with
  PROVENANCE.json, and `tools/cut_dataset_fixture.py` to recut it.
- Empty but valid site data files built from the fixture.
- The golden case runner (`tools/golden.py`), the benchmark template and its
  overlap arithmetic, and a SYNTHETIC release builder for known-answer tests.

### Removed

- The template demo (`template_demo/` and its schema, claim, page and caveat).
