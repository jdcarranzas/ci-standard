# Tanda 02 · El estándar recoge lo aprendido en el piloto (v1.0.1)

## CS-07 · Lecciones del piloto en `STANDARD.md`

**Como** quien adopta el estándar, **quiero** encontrar en `STANDARD.md` todo lo necesario para adoptarlo, **para** no tener que
leer el CHANGELOG.

**Criterios de aceptación**
- [x] §3 muestra el `ci.yml` de un repo **service** con `permissions: { contents: read, packages: write }` y explica por qué.
- [x] §3 explica `standard-ref`: debe coincidir con el `@ref` de `uses:`; cómo probar una rama del estándar pasando ambos.
- [x] §3 aclara que el perfil tool exige `Dockerfile` (gate `build`) y que la cobertura del contrato es `line-rate` de
      `coverage.xml`.
- [x] §3 confirma que `just check` = etapas 1–6 (incluye `regression` en tool/service).
- [x] `CHANGELOG.md` con la versión `1.0.1` (solo documentación); tag `v1.0.1` y tag `v1` movido.
