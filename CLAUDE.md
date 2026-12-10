# ci-standard

Repo del estándar de calidad: `STANDARD.md` (reglas), workflows reutilizables (`.github/workflows/*.yml` con `workflow_call`),
el esquema del contrato de métricas (`schemas/`) y fixtures para probar los workflows.

## Reglas al trabajar aquí

- Este repo lo consumen todos los demás: **un cambio aquí afecta a todos**. Cada cambio pasa por rama y PR.
- Todo workflow reutilizable se prueba con el workflow `self-test.yml` contra los fixtures de `tests/fixtures/` (un mini repo por
  lenguaje y perfil, uno que debe pasar y otro que debe fallar en cada gate).
- Versionado semántico ([STANDARD.md](STANDARD.md), "Cómo cambia el estándar"); `CHANGELOG.md` en cada versión.
- Nombres de jobs fijos (`hygiene`, `format`, `lint`, `types`, `test`, `regression`, `build`, `scan`, `publish`, `metrics`): la
  página del portafolio los lee por nombre. Cambiar un nombre es un cambio mayor.
- Acciones de terceros fijadas por SHA; `permissions` mínimos por job.
- Inputs con defaults sensatos; un repo debería adoptar el estándar con el `ci.yml` de 10 líneas de `STANDARD.md` §3.
- Las historias están en `docs/historias/`.
