# Tanda 03 · Métricas propias del repo llegan al contrato (v1.1.0)

## CS-08 · `metrics.extra.json` generado en CI llega al job `metrics`

**Contexto.** El job `metrics` hace un checkout limpio y solo lee `metrics.extra.json` si está versionado en el repo. Si el repo
lo genera durante `regression` (p. ej. journey-analytics con la verdad plantada recuperada y los tiempos por etapa), el archivo
se pierde: los jobs no comparten disco.

**Como** dueño de un repo, **quiero** que las métricas que mi regresión calcula lleguen al contrato, **para** que la página del
portafolio muestre evidencia medida en el mismo run y no un archivo versionado a mano.

**Criterios de aceptación**
- [x] `regression`: si al terminar existe `metrics.extra.json` en `working-directory`, lo sube como artefacto
      `metrics-extra` (retención corta, p. ej. 7 días). Si no existe, no falla.
- [x] `metrics`: descarga `metrics-extra` si existe; **precedencia**: el generado en el run gana sobre uno versionado en el repo,
      y el job lo anota en el log. Si no hay ninguno, sigue igual que hoy.
- [x] El archivo se valida con las mismas reglas de `read_extra` (solo `evals`, `graph`, `extra`); uno inválido falla `metrics`
      con mensaje claro.
- [x] Fixtures nuevos en `self-test`: `python-tool-extra-generated` (la receta `regression` escribe el archivo → el contrato
      trae `extra`) y `python-tool-extra-invalid` (claves no permitidas → falla `metrics`).
- [x] `STANDARD.md` §9 explica las dos formas (versionado o generado por `just regression`) y la precedencia.
- [x] `CHANGELOG.md` → `1.1.0` (compatible); tags `v1.1.0` y `v1` movido.
- [ ] Verificación con el piloto: un run de journey-analytics con `@v1` cuyo artefacto `portfolio-metrics` contiene `extra`
      (se confirma cuando journey-analytics cierre JA-16; anotarlo en el CHANGELOG).
