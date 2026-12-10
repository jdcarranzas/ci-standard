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
jobs:
  ci:
    uses: jdcarranzas/ci-standard/.github/workflows/python.yml@v1
    with:
      profile: tool        # explore | tool | service
```

## How it's tested

`self-test.yml` runs every reusable workflow against small fixture repos in `tests/fixtures/`: one that must pass and one that
must fail at each gate.

## Project status

v0 — standard written; reusable workflows in progress (see `docs/historias/`).
