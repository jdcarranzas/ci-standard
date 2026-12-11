# ci-standard

Shared quality standard and reusable GitHub Actions workflows for my projects.

## What it is

- [`STANDARD.md`](STANDARD.md): the rules every repo follows (quality profiles, pipeline stages, reproducibility, hygiene).
- `.github/workflows/`: reusable workflows (`workflow_call`), one per language, parameterized by profile.
- `schemas/portfolio-metrics.v1.schema.json`: the contract each repo publishes for the portfolio page.

## Why

One standard in one place instead of a slightly different copy in every repo. Repos pin a major version (`@v1`) and get fixes
automatically; breaking changes ship as a new major version and each repo migrates in its own PR.

## How to use it

```yaml
# .github/workflows/ci.yml
name: ci
on:
  push: { branches: [main] }
  pull_request:
  workflow_dispatch:
permissions:
  contents: read           # service: add `packages: write` (publish to GHCR)
jobs:
  ci:
    uses: jdcarranzas/ci-standard/.github/workflows/python.yml@v1
    with:
      profile: tool        # explore | tool | service
    secrets: inherit
```

The repo provides: `uv.lock`, a README with the five sections, `.gitignore`, and for tool/service a `Dockerfile` and a
`justfile` with a `regression` recipe. Optional: `metrics.extra.json` (`evals`, `graph`, `extra`) merged into
`portfolio-metrics.json`, either versioned or written by `just regression` in the run (the generated one wins).

| Input | Default | |
|---|---|---|
| `profile` | — | `explore` runs hygiene, format and tests (if any); `tool` adds lint, types, regression, build, scan (warning), metrics; `service` makes scan fail and publishes to GHCR on `main` and `v*` tags |
| `python-version` | `3.12` | |
| `working-directory` | `.` | Project folder inside the repo |
| `coverage-min` | `0` | Minimum coverage in percent |
| `max-module-lines` | `400` | Warning threshold |
| `publish` | `true` | service only |
| `standard-ref` | `v1` | Must match the `@ref` in `uses:` (the workflow cannot see it) |

## How it's tested

`self-test.yml` runs every reusable workflow against small fixture repos in `tests/fixtures/`: one that must pass and one that
must fail at each gate, plus a check of the contract a fixture's `metrics` job produces.

## Project status

**v1.1.0** (tag `v1` moves with compatible releases). `python.yml` implements all ten stages; the self-test covers one
passing fixture and one failing fixture per gate. Pilot: `journey-analytics` (profile tool). Not yet: workflows for Node and R,
and a `service` repo publishing to GHCR for real. See [`CHANGELOG.md`](CHANGELOG.md).
