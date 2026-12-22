# fixture-infra-ok

## What it is

A minimal infrastructure repo (shell scripts, a JSON config, a Dockerfile) used to test `infra.yml`.

## Reason

It must pass every gate of the tool profile with the code gates delegated to its `justfile`.

## How to run

`bash scripts/render.sh config/settings.json`

## How it's tested

`just test` writes two JUnit files and `reports/junit.xml`, which merges them; `just regression` compares the rendered
config with `expected/rendered.txt`.

## Project status

Test fixture.
