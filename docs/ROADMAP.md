# Roadmap: SECOP II — de ETL a plataforma de datos

> Documento vivo. Es un **plan general**, no una lista cerrada de tareas: el detalle de cada fase se define al empezarla (en issues del GitHub Project) y este documento se ajusta al cerrarla (registro de decisiones + changelog).

---

## 1. Objetivo

Llevar el proyecto desde el ETL actual (**v0.1.0**) hasta una **v1.0.0**: un pipeline ELT moderno con un producto final visible (página web con dashboards y API pública), que respalde en el CV las habilidades más pedidas para Data Engineer / Analytics Engineer junior.

**Criterio:** pocas herramientas, bien entendidas. Una herramienta nueva por fase.

## 2. Tecnologías

| Tecnología | Estado | Fase |
|------------|--------|------|
| Python, pandas, SQL, PostgreSQL, Docker, FastAPI, pytest | Ya en el proyecto | Todas |
| GitHub Actions | Ya en el proyecto (solo cron) → se amplía a CI | 0 |
| GitHub Projects, protección de ramas, ruff, pre-commit | Nuevo (flujo de trabajo) | 0 |
| CodeRabbit | Opcional, se evalúa | 0.2 |
| Capa raw / ELT en PostgreSQL (`jsonb`) | Nuevo (concepto) | 1 |
| **dbt** | Nueva | 2 |
| **Airflow** | Nueva | 3 |
| **AWS S3 + Parquet** | Nueva | 4 |
| **PySpark** (básico) | Nueva | 5 |
| Web + dashboards (por definir) | Nueva | 6 |

## 3. Arquitectura

**Hoy (v0.1.0)**
```
SECOP II API → Extract → Transform (pandas) → Load → PostgreSQL → FastAPI / Power BI
```

**Objetivo (v1.0.0)**
```
              ┌──────────────────────── Airflow ────────────────────────┐
SECOP II API → S3 raw (Parquet) → Postgres raw → dbt (staging → marts) → FastAPI + Web / dashboards
                     └→ PySpark (transformación alternativa, comparada con dbt)

CI: ruff + pytest + dbt build en cada PR
```

## 4. Principios

1. **El repo siempre funciona.** Lo viejo sigue vivo hasta que lo nuevo dé los mismos resultados.
2. **Una fase = un milestone + PRs a `main` + un tag** (`v0.2.0`, `v0.3.0`, …, `v1.0.0`).
3. **Todo entra a `main` por PR** (protección de rama activa). El código, además, con CI en verde.
4. **No romper la API**: los marts conservan los nombres de tabla/columna actuales o la API se migra en el mismo PR.
5. **Cada fase cierra con evidencia** en el README (capturas, enlaces, métricas) y con "debo poder explicar" respondido.

---

## 5. Fases

### Fase 0 — Orden de la casa · `v0.2.0`
**Tecnologías:** GitHub Projects, Milestones, GitHub Actions (CI), ruff, pre-commit, protección de ramas, CodeRabbit (opcional).

**0.1 — Organización**
- Tag `v0.1.0` + GitHub Release del estado actual
- Protección de `main` (ruleset: PR obligatorio, sin force push ni borrado)
- Subir este roadmap y enlazarlo desde el README
- GitHub Project (board) + milestones por fase + labels + issues de la Fase 0
- Revisar y completar la documentación

**0.2 — Código (por PR)**
- CI en cada PR: `ruff` + `pytest`
- Agregar el job de CI como check obligatorio en el ruleset de `main`
- Revisión de bugs y deuda (candidatos: un error de la API termina el pipeline como si no hubiera más datos; `$where` armado con f-strings; dependencias sin versión)
- Evaluar CodeRabbit (costo para repos públicos, utilidad real) y activarlo solo si vale la pena

**Debo poder explicar:** cómo es mi flujo de trabajo (issue → rama → PR → CI → review → merge → tag).

### Fase 1 — Capa raw (ETL → ELT) · `v0.3.0`
**Tecnologías:** PostgreSQL (`jsonb`), conceptos de ELT / bronze.

- Esquema `raw` con los datos de la API sin transformar
- Checkpoint y watermark en la base (reemplaza `offset.txt` y el `MAX()` sobre la tabla transformada)
- El flujo pandas sigue funcionando en paralelo

**Decidir al empezar:** raw append-only (historial de versiones de un contrato) vs. upsert.
**Debo poder explicar:** por qué guardar el dato crudo y qué pasa si el pipeline corre dos veces.

### Fase 2 — dbt · `v0.4.0`
**Tecnologías:** dbt-core, dbt-postgres, dbt_utils, dbt docs (GitHub Pages).

- Modelos staging → intermediate → marts, migrando la lógica de `src/transform/`
- Tests de dbt (incluye los de `quality_test.sql`) y `dbt build` en el CI
- Documentación y linaje publicados
- La API funciona sobre los marts; el código pandas se retira o pasa a `legacy/`

**Decidir al empezar:** nombres de los marts (alias para mantener los actuales) y llaves sustitutas.
**Debo poder explicar:** modelos incrementales, por qué separar staging de marts, qué detecta cada test.

### Fase 3 — Airflow · `v0.5.0`
**Tecnologías:** Apache Airflow (Docker Compose).

- DAG diario: extracción → dbt → validaciones
- Reintentos, alertas y backfill por intervalo de datos

**Decidir al empezar:** dónde corre en producción (el Droplet puede no tener RAM suficiente).
**Debo poder explicar:** qué pasa cuando falla una tarea, cómo hacer backfill sin duplicar y por qué Airflow y no cron.

### Fase 4 — AWS S3 + Parquet · `v0.6.0`
**Tecnologías:** AWS S3, IAM, AWS Budgets, Parquet (pyarrow).

- Zona raw en S3, Parquet particionado por fecha de ingesta
- S3 → Postgres raw dentro del DAG
- Alerta de presupuesto desde el día 1; usuario IAM con mínimo privilegio

**Debo poder explicar:** por qué Parquet y no CSV, para qué sirve particionar y cómo se limitan los permisos.

### Fase 5 — PySpark básico · `v0.7.0`
**Tecnologías:** PySpark (local en Docker o Databricks Free Edition).

- Notebook que lee el Parquet de S3 y reconstruye la tabla de hechos
- Comparación de resultados contra dbt, documentada

**Debo poder explicar:** Spark vs. pandas, lazy evaluation, y cuándo usaría Spark en lugar de dbt/Postgres.

### Fase 6 — Producto final · `v1.0.0`
**Tecnologías:** por definir al llegar. Candidatas: Evidence.dev o Streamlit (dashboards como código), Metabase (BI self-hosted), o un frontend propio sobre FastAPI.

- Página web pública con dashboards sobre los marts
- API desplegada y documentada
- README final con arquitectura, capturas y trade-offs; línea de CV

---

### Más adelante (después de v1.0.0)
Databricks / Delta Lake, Athena, Azure (ADLS, Data Factory), Terraform: solo si una vacante concreta lo pide.

---

## 6. Riesgos

| ID | Riesgo | Mitigación |
|----|--------|------------|
| R1 | Airflow necesita varios GB de RAM | Local para desarrollo; decidir producción en la Fase 3 |
| R2 | Romper la API al cambiar el esquema | Mantener nombres con alias; probar endpoints en el CI |
| R3 | Costos de AWS | Alerta de presupuesto, solo S3 |
| R4 | Conflictos de dependencias (dbt vs. Airflow) | Versiones fijas; Airflow en su propio contenedor |

## 7. Registro de decisiones

| Fecha | Fase | Decisión | Motivo |
|-------|------|----------|--------|
| 2026-12-01 | — | El estado actual es `v0.1.0`; `v1.0.0` es el producto final con web y dashboards | Dejar margen para crecer con versiones menores por fase |
| 2026-12-01 | — | Se agrega la Fase 0 (flujo de trabajo, CI, bugs, docs) | Trabajar con PRs, CI y revisión desde el inicio |
| 2026-12-01 | — | Roadmap como plan general; el detalle vive en issues | Evitar mantener las tareas en dos lugares |
| 2026-12-01 | 0 | Fase 0 en dos partes: 0.1 organización, 0.2 código; CodeRabbit se evalúa en 0.2 | CodeRabbit no es imprescindible y hay que confirmar su costo |
| 2026-12-01 | 0 | La protección de `main` se adelanta a la 0.1; desde ya todo entra por PR | Practicar el flujo de PR desde el primer cambio |

## 8. Changelog

### [Sin publicar]
- Roadmap creado.
- GitHub Project, milestones, labels y protección de `main`.
- Documentación revisada contra el código (README, arquitectura, diccionario, calidad de datos, `.env.example`).

### [0.1.0] — estado inicial
- ETL en pandas → esquema estrella en PostgreSQL.
- Extracción incremental con paginación por keyset.
- GitHub Actions (cron), Docker, FastAPI, pytest, validaciones SQL.
