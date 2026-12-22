# Tanda 04 · Workflow reutilizable para repos de infraestructura (v1.2.0)

## CS-09 · `infra.yml`: los mismos 10 jobs para un repo que no es de Python

**Contexto.** `keycloak-e2e` (service) junta Terraform, Docker, observabilidad y suites en Java, TypeScript, Python, Bash y
PowerShell. Su `just check` ya corre las etapas 1–6 con herramientas fijadas en contenedores, pero `python.yml` no le sirve:
supone uv, ruff, pyright y pytest, construye el `Dockerfile` de la raíz sin argumentos y no lee `.trivyignore`. KC-07 espera
esta versión para adoptar el estándar.

**Como** dueño de un repo de infraestructura, **quiero** un workflow reutilizable con los mismos 10 jobs, **para** adoptar el
estándar aunque el repo no sea de Python.

**Criterios de aceptación**
- [x] `infra.yml` con `workflow_call` y los nombres de job fijos. `format`, `lint`, `types`, `test` y `regression` corren la
      receta del mismo nombre del `justfile` del repo; si falta, fallan con mensaje claro (`test` y `types` quedan `n/a` en
      explore, como en `python.yml`).
- [x] `hygiene` y `publish` son copia exacta de los de `python.yml`; `build`, `scan` y `metrics` también, salvo lo que este
      workflow agrega. Un test unitario lo comprueba para que no se separen.
- [x] `build` acepta `dockerfile`, `build-context`, `build-args-file` (un archivo `KEY=valor`, como `versions.env`) y
      `build-args`, con los **nombres** de las claves que se pasan como `--build-arg` (en Keycloak, solo `KEYCLOAK_IMAGE`). El
      resto del archivo no se pasa. Si una clave no está en el archivo, `build` falla con un mensaje que la nombra.
- [x] `quality.tests` suma los JUnit de `junit-files` (patrones separados por espacio). Por defecto `reports/junit.xml`: en
      `keycloak-e2e` ese archivo ya une los `junit-*.xml`, y sumarlos todos contaría dos veces. Un fixture lo prueba (deja los
      dos archivos parciales y el unido; el contrato debe traer la cuenta del unido).
- [x] Los fallos esperados (`skipped`) se informan aparte en el log y no cuentan en `quality.tests` de `infra.yml`.
      `quality.coverage` se omite: no aplica a infraestructura y el esquema ya lo permite.
- [x] `metrics.py` es compartido: con lo que le pasa `python.yml`, el contrato sale igual que en `v1.1.0`. Se comprueba con los
      fixtures de Python actuales (`metrics.py` de `v1.1.0` y el nuevo sobre las mismas entradas, y los contratos del self-test).
- [x] `scan` lee el `.trivyignore` del repo y falla si una excepción no tiene fecha de revisión (`exp:AAAA-MM-DD`, la sintaxis de
      Trivy) o está vencida; con excepciones válidas, las CVE críticas siguen fallando en service y avisando en tool.
- [x] Fixtures: uno que pasa todo y uno que falla en cada gate (salvo `publish`, que no corre fuera de `main`, como en
      `python.yml`), comprobados en `self-test.yml`, que queda en verde. `python.yml` no cambia.
- [x] `STANDARD.md` §2: las filas "Keycloak plataforma" y "Keycloak verificación" pasan a ser una, `keycloak-e2e` (service).
      §3 explica cuándo usar `infra.yml` y la regla de `.trivyignore`.
- [x] **Piloto antes de publicar:** con el PR en verde se para. Sin fusionar ni crear tags, el dueño lo prueba desde
      `keycloak-e2e` con `uses:` y `standard-ref` apuntando a la rama, como en CS-05.
- [ ] `CHANGELOG.md` → `1.2.0` (compatible); tag `v1.2.0` y `v1` movido **después** del piloto y de que el dueño apruebe el PR.
