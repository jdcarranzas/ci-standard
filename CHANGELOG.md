# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) · Versionado semántico.

## [Unreleased]

## [1.2.0] - 2026-12-22

Compatible: `python.yml` no cambia y el contrato de un repo de Python sale igual que con 1.1.0.

### Added
- **`infra.yml`** (CS-09), workflow reutilizable para repos de infraestructura con los mismos 10 jobs. `format`, `lint`,
  `types`, `test` y `regression` corren la receta del mismo nombre del `justfile`; `hygiene` y `publish` son copia exacta de
  `python.yml`, y `build`, `scan` y `metrics` difieren solo en:
  - `build`: inputs `build-context`, `dockerfile`, `build-args-file` y `build-args` (solo las claves nombradas; una que falta
    hace fallar `build` con su nombre).
  - `test` y `metrics`: `quality.tests` suma los JUnit de `junit-files` (default `reports/junit.xml`, para no contar dos veces
    un reporte unido y sus partes); los `skipped` se informan y no cuentan; sin `quality.coverage`.
  - `scan`: lee el `.trivyignore` del repo; una excepción sin `exp:AAAA-MM-DD` o vencida hace fallar `scan` en cualquier perfil
    (`scripts/check_trivyignore.py`).
- `metrics.py`: `--junit` se puede repetir y `--exclude-skipped` (solo lo usa `infra.yml`); el log informa tests y skipped.
  Con un solo `--junit` y sin la opción, el resultado es el de 1.1.0 (comprobado con los 13 fixtures de Python).
- Fixtures `infra-tool-ok` (contrato con `quality.tests = 3` del reporte unido y sin `coverage`) y uno que falla por gate:
  `hygiene`, `format`, `lint`, `types`, `test`, `regression`, `build` (clave ausente en `versions.env`), `scan` (excepciones
  sin fecha y vencida) y `metrics`. `verify_self_test.py` compara contratos anidados (`null` = ausente).
- `tests/test_workflows.py`: mismos nombres de job, `hygiene` y `publish` idénticos, mismos SHA de acciones y permisos mínimos.

### Changed
- `STANDARD.md` §2: "Keycloak plataforma" y "Keycloak verificación" pasan a ser `keycloak-e2e` (service). §3 explica
  `infra.yml` y la regla de `.trivyignore`.

### Pendiente
- `python.yml` sigue sin leer `.trivyignore` (su `scan` no hace checkout); no se cambió para no alterar su comportamiento.
- `publish` de `infra.yml` sin fixture: solo corre en `main` o tags (igual que en `python.yml`); lo cubre la copia exacta.
  El piloto tampoco lo ejercitó: correrá por primera vez al fusionar KC-07 en `keycloak-e2e`.

### Aprendido en el piloto (`keycloak-e2e`, KC-07, perfil service)
- Los gates 1–8 y `metrics` pasaron sin cambiar `infra.yml` ([run](https://github.com/jdcarranzas/keycloak-e2e/actions/runs/51051675648),
  unos 16 min). El contrato trae `image`, `extra` y `quality.tests` = 45: 46 casos menos un fallo esperado.
- El CI frena un cambio roto: con el umbral de una alerta alterado falló `test` y no corrieron `regression`, `build`, `scan` ni
  `publish` ([run](https://github.com/jdcarranzas/keycloak-e2e/actions/runs/51051687676)).
- **Los jobs no comparten disco, tampoco para `just regression`:** si lee un reporte que escribió `just test`, en local funciona y
  en CI no lo encuentra. El piloto habría publicado un 0 falso en `extra`; lo que falta se omite, no se reporta como 0.
- En un PR, `commit` del contrato es el merge temporal de GitHub e `image` es la imagen local del runner; la referencia de GHCR
  solo aparece cuando corre `publish`.
- `scan` solo informa CVE críticas con corrección. Un repo que publicaba el reporte completo de Trivy lo pierde al migrar.

## [1.1.0] - 2026-12-10

Compatible: un repo sin `metrics.extra.json`, o con uno versionado, obtiene el mismo contrato que con 1.0.1.

### Added
- **`metrics.extra.json` generado en CI** (CS-08). Si al terminar `regression` existe `metrics.extra.json` en
  `working-directory`, se sube como artefacto `metrics-extra` (7 días) y el job `metrics` lo usa. **Precedencia:** el generado
  en el run gana sobre el versionado en el repo; el log de `metrics` dice cuál usó.
- Mensajes de error de `metrics.extra.json` con las claves que sobran, JSON inválido o algo que no es un objeto.
- Fixtures `python-tool-extra-generated` (versionado y generado a la vez: el contrato trae el generado) y
  `python-tool-extra-invalid` (la regresión escribe una clave no permitida: falla `metrics`). El job `verify` del self-test
  ahora también revisa el contenido de `portfolio-metrics.json` de los fixtures con `contract` en `expected.json`.

### Pendiente
- Verificación con el piloto: un run de `journey-analytics` con `@v1` cuyo `portfolio-metrics` trae `extra`. Se confirma
  cuando `journey-analytics` cierre JA-16 (genera `metrics.extra.json` en `just regression`).

## [1.0.1] - 2026-12-10

Solo documentación: ningún workflow, script ni esquema cambia.

### Changed
- `STANDARD.md` §3 recoge las lecciones del piloto (CS-07): `ci.yml` de un repo **service** con
  `permissions: { contents: read, packages: write }` y por qué va en el `ci.yml` y no en el job (`startup_failure`);
  `standard-ref` = `@ref` de `uses:` y cómo probar una rama del estándar; qué archivos debe traer el repo por perfil
  (`Dockerfile` en tool/service); `just check` = etapas 1–6 con `regression`; cobertura del contrato = `line-rate` de
  `coverage.xml`.

## [1.0.0] - 2026-12-10

### Added
- `STANDARD.md` v1: perfiles explore/tool/service, pipeline de 10 etapas, reproducibilidad, higiene, forma de trabajo, contrato de
  métricas.
- Borrador del esquema `portfolio-metrics/v1`.
- `python.yml` (reusable): `hygiene` → `format` → `lint` → `types` → `test` → `regression` → `build` → `scan` → `publish`, y
  `metrics` al final. Inputs: `profile`, `python-version`, `working-directory`, `coverage-min`, `max-module-lines`, `publish`,
  `standard-ref`, `report-only` (CS-01…CS-04).
- `scripts/`: chequeos de README, archivos > 5 MB, tamaño de módulos, `metrics.py` (arma y valida `portfolio-metrics.json`) y
  `verify_self_test.py`.
- `self-test.yml` con 11 fixtures en `tests/fixtures/` (uno pasa; cada otro falla exactamente en su gate).

### Ajustes de la adopción piloto (CS-05, `journey-analytics`)
Medido en los runs reales; lo que hubo que cambiar respecto de las historias o del primer diseño:
- **`publish` no declara `permissions`.** Pedir `packages: write` en el job anidado hace que el run del repo que llama termine en
  `startup_failure` si su `ci.yml` no lo concede, aunque `publish` no corra (perfil tool). Ahora hereda el token: los repos
  **service** deben poner `permissions: { contents: read, packages: write }` en su `ci.yml`.
- **uv fijado** (`0.13.14`, la misma de la imagen `ghcr.io/astral-sh/uv` de los Dockerfiles). Sin `version`, `setup-uv` avisaba
  "Falling back to latest" en repos sin `required-version`.
- **`standard-ref` debe coincidir con el `@ref` de `uses:`.** Un workflow reusable no sabe con qué ref lo llamaron, así que los
  scripts del estándar se buscan en `standard-ref` (default `v1`). Mientras se prueba una rama, se pasan ambos.
- **Cobertura del contrato = `line-rate` de `coverage.xml`.** Con `branch = true` la terminal de pytest-cov muestra el total con
  ramas (95 % en el piloto) y el contrato la de líneas (0.9686). Se deja así y se documenta.
- **Un repo `tool` necesita `Dockerfile`** para pasar `build`: el piloto no tenía; se agregó (multi-stage, base por digest, no root).
- **`report-only` (solo self-test).** Un job que llama a un workflow reusable no admite `continue-on-error`; los fixtures que deben
  fallar corren con `report-only: true` y cada job publica `pass/fail/warn` como output para que `verify` lo compare.
- El piloto pasó todos los gates al primer run: golden `ALL IDENTICAL` + determinismo en `regression`, 98 tests, imagen de
  171.6 MB sin CVE críticas con arreglo, `portfolio-metrics.json` válido. Su CI local (golden + determinismo como jobs propios y el
  artefacto con las tablas del run) queda cubierto por `just regression`; el artefacto de tablas se pierde.
