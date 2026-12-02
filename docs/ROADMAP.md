# Roadmap: SECOP II — from ETL to data platform

> Living document. This is a **high-level plan**, not a fixed task list: the details of each phase are defined when it starts (as issues in the GitHub Project), and this document is updated when it ends (decision log + changelog).

---

## 1. Goal

Take the project from the current ETL (**v0.1.0**) to a **v1.0.0**: a modern ELT pipeline with a visible end product (a website with dashboards and a public API), backing up on a resume the skills most requested for junior Data Engineer / Analytics Engineer roles.

**Rule:** few tools, well understood. One new tool per phase.

## 2. Technologies

| Technology | Status | Phase |
|------------|--------|-------|
| Python, pandas, SQL, PostgreSQL, Docker, FastAPI, pytest | Already in the project | All |
| GitHub Actions | Already in the project (cron only) → extended to CI | 0 |
| GitHub Projects, branch protection, ruff, pre-commit | New (workflow) | 0 |
| CodeRabbit | Adopted (free OSS plan) | 0.2 |
| Raw layer / ELT in PostgreSQL (`jsonb`) | New (concept) | 1 |
| **dbt** | New | 2 |
| **Airflow** | New | 3 |
| **AWS S3 + Parquet** | New | 4 |
| **PySpark** (basic) | New | 5 |
| Website + dashboards (to be decided) | New | 6 |

## 3. Architecture

**Today (v0.1.0)**
```
SECOP II API → Extract → Transform (pandas) → Load → PostgreSQL → FastAPI / Power BI
```

**Target (v1.0.0)**
```
              ┌──────────────────────── Airflow ────────────────────────┐
SECOP II API → S3 raw (Parquet) → Postgres raw → dbt (staging → marts) → FastAPI + Web / dashboards
                     └→ PySpark (alternative transformation, compared against dbt)

CI: ruff + pytest + dbt build on every PR
```

## 4. Principles

1. **The repo always works.** The old flow stays alive until the new one produces the same results.
2. **One phase = one milestone + PRs to `main` + one tag** (`v0.2.0`, `v0.3.0`, …, `v1.0.0`).
3. **Everything reaches `main` through a PR** (branch protection is active). Code changes also need a green CI.
4. **Don't break the API**: marts keep the current table/column names, or the API is migrated in the same PR.
5. **Every phase closes with evidence** in the README (screenshots, links, metrics) and with its "I should be able to explain" answered.

---

## 5. Phases

### Phase 0 — Housekeeping · `v0.2.0`
**Technologies:** GitHub Projects, Milestones, GitHub Actions (CI), ruff, pre-commit, branch protection, CodeRabbit (optional).

**0.1 — Organization** ✅
- Tag `v0.1.0` + GitHub Release of the current state
- Protect `main` (ruleset: PR required, no force push or deletion)
- Add this roadmap and link it from the README
- GitHub Project (board) + one milestone per phase + labels + Phase 0 issues
- Review and complete the documentation

**0.2 — Code (via PR)**
- CI on every PR: `ruff` + `pytest`
- Add the CI job as a required check in the `main` ruleset
- Fix bugs and tech debt (candidates: an API error ends the pipeline as if there were no more data; `$where` built with f-strings; unpinned dependencies), released as patch `v0.1.1`
- Evaluate CodeRabbit (cost for public repos, real usefulness) and enable it only if worth it: adopted

**I should be able to explain:** my workflow (issue → branch → PR → CI → review → merge → tag).

### Phase 1 — Raw layer (ETL → ELT) · `v0.3.0`
**Technologies:** PostgreSQL (`jsonb`), ELT / bronze layer concepts.

- `raw` schema with the untransformed API data
- Checkpoint and watermark stored in the database (replacing `offset.txt` and the `MAX()` over the transformed table)
- The pandas flow keeps running in parallel

**Decide when starting:** append-only raw (version history of a contract) vs. upsert.
**I should be able to explain:** why store the raw data, and what happens if the pipeline runs twice.

### Phase 2 — dbt · `v0.4.0`
**Technologies:** dbt-core, dbt-postgres, dbt_utils, dbt docs (GitHub Pages).

- Staging → intermediate → marts models, migrating the logic from `src/transform/`
- dbt tests (including those in `quality_test.sql`) and `dbt build` in CI
- Published documentation and lineage
- The API runs on the marts; the pandas code is removed or moved to `legacy/`

**Decide when starting:** mart names (aliases to keep the current ones) and surrogate keys.
**I should be able to explain:** incremental models, why staging is separate from marts, what each test catches.

### Phase 3 — Airflow · `v0.5.0`
**Technologies:** Apache Airflow (Docker Compose).

- Daily DAG: extract → dbt → quality checks
- Retries, alerts and backfills based on the data interval

**Decide when starting:** where it runs in production (the Droplet may not have enough RAM).
**I should be able to explain:** what happens when a task fails, how to backfill without duplicates, and why Airflow instead of cron.

### Phase 4 — AWS S3 + Parquet · `v0.6.0`
**Technologies:** AWS S3, IAM, AWS Budgets, Parquet (pyarrow).

- Raw zone in S3, Parquet partitioned by ingestion date
- S3 → Postgres raw inside the DAG
- Budget alert from day 1; least-privilege IAM user

**I should be able to explain:** why Parquet instead of CSV, what partitioning is for, and how IAM permissions are restricted.

### Phase 5 — Basic PySpark · `v0.7.0`
**Technologies:** PySpark (local in Docker or Databricks Free Edition).

- Notebook that reads the Parquet from S3 and rebuilds the fact table
- Documented comparison of the results against dbt

**I should be able to explain:** Spark vs. pandas, lazy evaluation, and when I would use Spark instead of dbt/Postgres.

### Phase 6 — Final product · `v1.0.0`
**Technologies:** to be decided when we get there. Candidates: Evidence.dev or Streamlit (dashboards as code), Metabase (self-hosted BI), or a custom frontend on top of FastAPI.

- Public website with dashboards over the marts
- Deployed and documented API
- Final README with architecture, screenshots and trade-offs; resume line

---

### Later (after v1.0.0)
Databricks / Delta Lake, Athena, Azure (ADLS, Data Factory), Terraform: only if a specific job posting asks for them.

---

## 6. Risks

| ID | Risk | Mitigation |
|----|------|------------|
| R1 | Airflow needs several GB of RAM | Local for development; decide production in Phase 3 |
| R2 | Breaking the API when the schema changes | Keep names with aliases; test endpoints in CI |
| R3 | AWS costs | Budget alert, S3 only |
| R4 | Dependency conflicts (dbt vs. Airflow) | Pinned versions; Airflow in its own container |

## 7. Decision log

| Date | Phase | Decision | Reason |
|------|-------|----------|--------|
| 2026-12-01 | — | The current state is `v0.1.0`; `v1.0.0` is the final product with website and dashboards | Leave room to grow with one minor version per phase |
| 2026-12-01 | — | Phase 0 added (workflow, CI, bugs, docs) | Work with PRs, CI and reviews from the start |
| 2026-12-01 | — | Roadmap as a high-level plan; details live in issues | Avoid keeping tasks in two places |
| 2026-12-01 | 0 | Phase 0 split in two: 0.1 organization, 0.2 code; CodeRabbit evaluated in 0.2 | CodeRabbit is not essential and its cost must be confirmed |
| 2026-12-01 | 0 | `main` protection moved forward to 0.1; everything goes through PRs from now on | Practice the PR workflow from the very first change |
| 2026-12-01 | 0 | All documentation and the GitHub Project in English | Consistency with the codebase and a wider audience |
| 2026-12-01 | 0 | Python 3.12 and pandas pinned to 2.3.x (not 3.x) | pandas 3 changes defaults (string dtype, copy-on-write) and deprecates `inplace`; migrating is a separate task |
| 2026-12-02 | 0 | Bug fixes ship as patch releases of the current version (`v0.1.1`), not with the phase's minor tag | Fixes to the existing pipeline aren't new features; release them as soon as they're merged |
| 2026-12-02 | 0 | CodeRabbit kept (free OSS plan; reviews triggered with `@coderabbitai review` until the repo has 10 stars) | Tried on #20: one useful, low-noise finding at no cost |

## 8. Changelog

### [Unreleased]

### [0.1.1] — pipeline fixes
- API errors fail the run (non-zero exit) instead of ending it as if there were no more data (#10).
- Incremental mode computes its start dates once per run, so it no longer skips rows; `$where` built in one tested function with quote escaping (#11).
- CI (ruff + pytest) on every PR, pre-commit hooks, pinned dependencies.
- CodeRabbit reviews on pull requests.
- Roadmap created.
- GitHub Project, milestones, labels and `main` protection.
- Documentation reviewed against the code (README, architecture, data dictionary, data quality, `.env.example`).
- Roadmap and GitHub Project translated to English.

### [0.1.0] — initial state
- pandas ETL → star schema in PostgreSQL.
- Incremental extraction with keyset pagination.
- GitHub Actions (cron), Docker, FastAPI, pytest, SQL quality checks.
