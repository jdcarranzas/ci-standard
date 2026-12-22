# Estándar de proyectos (v1)

Reglas comunes a todos los repos del portafolio. Este archivo vive en `ci-standard` y es la **única copia**: `proyectos/CLAUDE.md`
lo importa. Cambiarlo es cambiar el estándar (ver "Cómo cambia el estándar" al final).

> **Calidad** = que otra persona, o yo en seis meses, pueda entender y cambiar el código con seguridad y a bajo costo.
> **Marca de la casa:** medir antes de confiar y dejar rastro de por qué se decidió lo que se decidió.

## 1. Alcance de trabajo

- Cada subcarpeta de `proyectos/` es un **repo independiente**. Claude Code se abre **dentro** del repo en el que se trabaja y
  solo modifica archivos de ese repo.
- Lectura permitida fuera del repo: solo `ci-standard/` y `project-template/` (referencia del estándar). Nada más: ni repos
  hermanos ni carpetas superiores. Los proyectos clean-room tienen reglas más estrictas en su propio `CLAUDE.md`.
- Los cambios al estándar se hacen en una sesión abierta en `ci-standard/`, nunca desde otro repo.
- Si el `CLAUDE.md` del proyecto contradice este archivo, manda el del proyecto **solo** si lo justifica (ADR o nota explícita).

## 2. Perfiles de calidad

La calidad es proporcional al problema. Cada repo declara su perfil en `.github/workflows/ci.yml` (input `profile`) y en su
`CLAUDE.md`. Subir de perfil exige todo lo del anterior.

| Perfil | Para qué | Exige |
|---|---|---|
| **explore** | Notebooks, análisis, investigación, prototipos | Higiene · formato · entorno reproducible (lockfile) · README mínimo · sin secretos ni binarios grandes |
| **tool** | Pipelines, herramientas, librerías, motores | explore + lint · tipos · tests o harness de regresión · Dockerfile · CI completo · contrato de métricas |
| **service** | Algo expuesto a usuarios (API, web) | tool + contratos de API · `/health` y `/ready` · escaneo de imagen · imagen publicada · observabilidad · ADRs · manejo de fallos y degradación |

### Repos y su perfil

| Proyecto | Perfil | Gates propios además del perfil |
|---|---|---|
| journey-analytics | tool | Golden master `ALL IDENTICAL`, determinismo, verdad plantada |
| AI News Agent | tool | Cobertura ≥ 90 %, ningún test llama a un LLM real, eval del filtro como job opcional |
| IncidentOps | service | import-linter (hexagonal), evals deterministas en CI; evals con juez LLM manuales o programados |
| Siembra Futuro | service | dependency-cruiser, BDD, test sin PII |
| keycloak-e2e | service | `infra.yml`; TFLint, Checkov, conftest, promtool; suites smoke por PR y completas programadas; es la **referencia** del estándar |
| Artículo / tesis | explore | Simulación corta en CI |
| RunForestRun | tool | `R CMD check` |
| Página del portafolio | tool | Build, enlaces rotos, Lighthouse ≥ 95, validación de contratos |

## 3. Pipeline estándar

Cada repo tiene **un archivo corto** que llama al workflow reutilizable de su lenguaje y perfil:

```yaml
# .github/workflows/ci.yml
name: ci
on:
  push: { branches: [main] }
  pull_request:
  workflow_dispatch:
permissions:
  contents: read
jobs:
  ci:
    uses: jdcarranzas/ci-standard/.github/workflows/python.yml@v1
    with:
      profile: tool
      python-version: "3.12"
    secrets: inherit
```

Un repo **service** concede además `packages: write`, que usa `publish` para subir la imagen a GHCR:

```yaml
permissions:
  contents: read
  packages: write
jobs:
  ci:
    uses: jdcarranzas/ci-standard/.github/workflows/python.yml@v1
    with:
      profile: service
    secrets: inherit
```

Por qué en el `ci.yml` y no en el job: un job de un workflow reutilizable que **pide** un permiso que el `ci.yml` no concede
hace fallar el run entero al arrancar (`startup_failure`), aunque ese job no llegue a correr. Por eso `publish` no declara
permisos y hereda los del `ci.yml`; en tool y explore basta con `contents: read`.

**`standard-ref`.** Un workflow reutilizable no sabe con qué `@ref` lo llamaron, así que baja los scripts del estándar
(`scripts/`) del ref que dice el input `standard-ref` (default `v1`). Regla: `standard-ref` = el `@ref` de `uses:`. Con `@v1`
no hay que pasarlo. Para probar una rama del estándar en un repo se cambian **los dos**, en una rama de prueba de ese repo:

```yaml
    uses: jdcarranzas/ci-standard/.github/workflows/python.yml@<rama>
    with:
      profile: tool
      standard-ref: <rama>
```

**Repos de infraestructura: `infra.yml`.** Para un repo que no es de Python (Terraform, Docker, observabilidad, suites en
varios lenguajes), `uses: jdcarranzas/ci-standard/.github/workflows/infra.yml@v1`. Los 10 jobs son los mismos; `format`,
`lint`, `types`, `test` y `regression` corren la receta del mismo nombre del `justfile` (las cinco obligatorias en tool y
service). `hygiene`, `build`, `scan`, `publish` y `metrics` son los de `python.yml`, con estas diferencias:

- `build`: `build-context` y `dockerfile` dicen qué imagen se construye; `build-args-file` (p. ej. `versions.env`) y
  `build-args` (nombres de claves) dicen qué argumentos recibe. Solo pasan las claves nombradas; si falta una, `build` falla.
- `test`: `quality.tests` suma los JUnit de `junit-files` (default `reports/junit.xml`: si ese archivo ya une a los demás, no
  se listan los parciales). Los `skipped` (fallos esperados) se informan en el log y no cuentan. No hay `quality.coverage`.
- `scan`: usa el `.trivyignore` del repo. Cada excepción lleva fecha de revisión con la sintaxis de Trivy
  (`CVE-AAAA-NNNN exp:AAAA-MM-DD`); una sin fecha o vencida hace fallar `scan` en cualquier perfil.

**Lo que el repo debe traer** para que los gates pasen:

| Perfil | Archivos |
|---|---|
| todos | Lockfile, `.gitignore`, README con las 5 secciones (§5) |
| tool, service | `justfile` con la receta `regression` (etapa 6) y `Dockerfile` (lo construye `build`; sin él, `build` falla). Con `infra.yml`, además las recetas `format`, `lint`, `types` y `test` |
| opcional | `metrics.extra.json` con `evals`, `graph` o `extra`, versionado o escrito por `just regression`: se suma a `portfolio-metrics.json` (§9) |

Etapas, en orden. Cada una es un job con nombre fijo (la página del portafolio los lee por nombre):

| # | Job | explore | tool | service | Qué hace |
|---|---|---|---|---|---|
| 1 | `hygiene` | ✓ | ✓ | ✓ | Secretos (gitleaks), archivos > 5 MB, README con secciones mínimas, `.gitignore` presente |
| 2 | `format` | ✓ | ✓ | ✓ | Formato sin cambios (ruff format / prettier / styler) |
| 3 | `lint` | — | ✓ | ✓ | ruff / eslint / lintr; tamaño de módulos (aviso > 400 líneas) |
| 4 | `types` | — | ✓ | ✓ | pyright / `tsc --noEmit` |
| 5 | `test` | ◐ | ✓ | ✓ | Tests con cobertura; ◐ = solo si existen |
| 6 | `regression` | — | ✓ | ✓ | Harness, golden master o evals deterministas (lo define el repo con `just regression`) |
| 7 | `build` | — | ✓ | ✓ | Imagen Docker multi-stage |
| 8 | `scan` | — | ◐ | ✓ | Trivy sobre la imagen (◐ = aviso en tool, falla en service) |
| 9 | `publish` | — | — | ✓ | Push a GHCR con tag por SHA (+ versión en tags), solo en `main` |
| 10 | `metrics` | — | ✓ | ✓ | Genera `portfolio-metrics.json`, lo valida contra el esquema y lo sube como artefacto |

Reglas del pipeline:

- **Un solo comando de verificación:** `just check` corre localmente lo mismo que CI (etapas 1–6): en tool y service incluye
  `regression`. CI, agentes y yo usamos el mismo comando. `just` funciona igual en Windows, macOS y Linux. Las etapas 7–10
  (imagen y métricas) solo corren en CI.
- **Cobertura del contrato:** `quality.coverage` es el `line-rate` de `coverage.xml` (solo líneas). Si el repo mide ramas
  (`branch = true`), el total que imprime pytest-cov en la terminal incluye ramas y puede ser menor; el gate `coverage-min`
  usa el total de pytest-cov.
- Los jobs pesados (evals con LLM, benchmarks, suites completas) van en workflows aparte con `workflow_dispatch` y/o `schedule`.
- Ningún job de CI llama a servicios pagos ni a LLMs reales. Los secretos solo se usan en workflows manuales o programados.
- Acciones de terceros fijadas por SHA, no por tag.
- Permisos mínimos: `permissions: contents: read` por defecto; cada job pide solo lo que necesita.

## 4. Reproducibilidad

- Lockfile siempre: `uv.lock`, `package-lock.json`/`pnpm-lock.yaml`, `renv.lock`, `.terraform.lock.hcl`.
- Imágenes multi-stage, base fijada por **digest**, usuario no root.
- `docker compose` que levante lo necesario para `just check` cuando hay servicios (bases de datos, etc.).
- Tag inmutable por SHA del commit, además de la versión.
- Python: 3.12 con uv. Node: LTS con pnpm. R: renv.

## 5. Higiene del repo

| Problema | Regla |
|---|---|
| Binarios y basura (zips, `.RData`, modelos, logs, resultados) | Fuera del repo: releases, artefactos de CI o almacenamiento externo. CI falla con archivos > 5 MB |
| Secretos | Nunca en el repo; `.env.example` con nombres y sin valores; gitleaks en CI |
| README | Secciones obligatorias: **What it is · Why · How to run · How it's tested · Project status** |
| Módulos gigantes | Aviso > 400 líneas por módulo o > 60 por función; se divide con el harness como red |
| Notebooks como producción | La lógica vive en módulos testeables; los notebooks solo exploran u orquestan, y se guardan sin outputs |
| Historial con ruido | Commits con significado; nada de commits automáticos de bitácora |

## 6. Forma de trabajo

- **Spec antes que código** en proyectos nuevos: `docs/spec/`. Historias en `docs/historias/` por tandas de 3 a 8.
- **Una historia = una rama = un PR.** Nada directo a `main`. Rama `<id>-<tema-corto>`.
- **Conventional commits** (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `ci:`, `chore:`).
- **Decisiones con su porqué:** ADR corto en `docs/adr/NNNN-titulo.md` (contexto, decisión, alternativas, consecuencias).
- **El PR dice:** qué historia, qué cambió, qué **no** cambió, cómo se validó (comandos y resultado tal cual, también si algo
  falló) y qué queda pendiente.
- **Toda opción nueva de comportamiento es opcional** por config cuando el proyecto tiene red de regresión: sin activarla, la
  regresión no cambia.
- No cambiar lo acordado ni agregar alcance sin preguntar: proponer primero.

## 7. IA dentro de los proyectos

- Frontera explícita entre lo determinista y la IA: la IA explica o propone; las reglas y los números salen de código verificable.
- Medir antes de confiar: golden sets, evals, juez calibrado contra criterio humano.
- Resultados analíticos se redactan como **asociación, no causa**.
- Errores de la IA relevantes se registran (qué falló, evidencia, corrección, prevención).

## 8. Idioma

- Código, identificadores, nombres de columnas, mensajes de commit y README público: **inglés**.
- Specs, historias, ADRs y documentación interna: español.

## 9. Contrato de métricas para el portafolio

El job `metrics` escribe `portfolio-metrics.json` (esquema `schemas/portfolio-metrics.v1.schema.json` de este repo) y lo sube como
artefacto `portfolio-metrics`. La página lo recoge con un cron y calcula los tiempos del pipeline desde la API de Actions (un job
no conoce la duración de su propio run). Si el contrato es inválido, falla el CI del repo y también el build de la página.

**Métricas propias del repo** (`metrics.extra.json`, solo las claves `evals`, `graph` y `extra`). Dos formas:

- **Versionado** en `working-directory`: para valores que no cambian en cada run.
- **Generado por `just regression`** en `working-directory`: para lo que la regresión mide en el mismo run (verdad plantada
  recuperada, tiempos por etapa…). `regression` lo sube como artefacto `metrics-extra` (7 días) y `metrics` lo descarga, porque
  los jobs no comparten disco. Si la regresión falla, se sube igual lo que haya escrito.

**Precedencia:** el generado en el run gana sobre el versionado; si son idénticos, cuenta como versionado. El log de `metrics`
dice cuál usó. Un archivo con otras claves, JSON inválido o que no es un objeto hace fallar `metrics` con el motivo.

## 10. Créditos y procedencia

- Trabajo en equipo: el README dice quiénes participaron y cuál fue mi rol.
- Proyectos clean-room: nada de código, datos, nombres ni documentos de terceros; solo la spec propia.

## Cómo cambia el estándar

1. Sesión en `ci-standard/`, rama y PR como cualquier repo.
2. Cambios compatibles → versión menor (`v1.1.0`); se mueve el tag `v1`. Cambios que rompen → `v2.0.0` y tag `v2`; cada repo
   migra con su propio PR.
3. Toda versión se anota en `CHANGELOG.md`, y los workflows se prueban contra los fixtures de `tests/fixtures/` antes del tag.
