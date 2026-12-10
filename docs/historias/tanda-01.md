# Tanda 01 · Workflow reutilizable de Python (v1.0.0)

**Objetivo:** que `journey-analytics` y el AI News Agent adopten el estándar con el `ci.yml` de 10 líneas, y que `v1.0.0` quede
publicado con su tag.

Orden: CS-01 → CS-02 → CS-03 → CS-04 → CS-05 → CS-06.

## CS-01 · Fixtures y self-test

- [x] `tests/fixtures/python-tool-ok/`: mini paquete con uv, ruff, pyright, pytest, Dockerfile y `justfile` (`check`, `regression`)
      que pasa todo.
- [x] Fixtures que fallan, uno por gate: secreto falso, archivo de 6 MB, README sin secciones, formato roto, error de lint, error de
      tipos, test que falla, regresión que falla, imagen con vulnerabilidad crítica conocida.
- [x] `self-test.yml` llama al workflow reutilizable **local** (`uses: ./.github/workflows/python.yml`) sobre cada fixture y
      verifica que pasa o falla en el job esperado.

## CS-02 · `python.yml`: hygiene, format, lint, types, test

- [x] `workflow_call` con inputs: `profile` (explore | tool | service), `python-version` (3.12), `working-directory` (.),
      `coverage-min` (0), `max-module-lines` (400).
- [x] Jobs con los nombres fijos de `STANDARD.md` §3; cada uno se salta según el perfil.
- [x] uv con caché; acciones de terceros fijadas por SHA; `permissions: contents: read`.
- [x] Chequeo de README: secciones obligatorias de §5; chequeo de archivos > 5 MB; gitleaks.

## CS-03 · `python.yml`: regression, build, scan, publish

- [x] `regression` corre `just regression` si existe (falla en tool/service si no existe).
- [x] `build` con Docker Buildx y caché de GitHub; `scan` con Trivy (aviso en tool, falla en service).
- [x] `publish` solo en `main` y perfil service: GHCR con tag por SHA y `latest`; pide `packages: write` solo en ese job.

## CS-04 · `metrics`

- [x] Script que arma `portfolio-metrics.json` desde los resultados de los jobs (tests, cobertura, gates, digest de imagen) más un
      `metrics.extra.json` opcional del repo.
- [x] Validación contra `schemas/portfolio-metrics.v1.schema.json`; falla si es inválido.
- [x] Sube el artefacto `portfolio-metrics`.

## CS-05 · Adopción piloto

- [x] PR en `journey-analytics` que reemplaza su CI local por el `ci.yml` que llama a `ci-standard@v1` (rama de prueba apuntando
      a la rama de `ci-standard` hasta el tag).
- [x] Anotar en `CHANGELOG.md` lo que hubo que ajustar.

## CS-06 · Release v1.0.0

- [x] `CHANGELOG.md`, tag `v1.0.0` y tag móvil `v1`.
- [x] README actualizado con el estado.
