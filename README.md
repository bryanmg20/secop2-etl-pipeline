# SECOP II ETL Pipeline

<p align="center">

[![CI](https://github.com/bryanmg20/secop2-etl-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/bryanmg20/secop2-etl-pipeline/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![DigitalOcean](https://img.shields.io/badge/DigitalOcean-Droplet-0080FF?logo=digitalocean&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automated-2088FF?logo=githubactions&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi&logoColor=white)

</p>

ETL pipeline that incrementally extracts Colombian public procurement contracts from **SECOP II**, transforms the data into a dimensional model, and loads it into a PostgreSQL data warehouse designed for analytical workloads.

---

## Overview

SECOP II is Colombia's official public procurement platform and publishes millions of contract records through the Socrata Open Data API.

This project automates the complete ETL process by:

- Extracting contract data incrementally from the SECOP II API.
- Cleaning and validating raw records.
- Transforming the data into a Star Schema.
- Loading the processed data into PostgreSQL.
- Running daily: a scheduled GitHub Actions workflow triggers the pipeline on a DigitalOcean Droplet.

---

## FastApi Examples

![Top providers](assets/api/top-providers.png)

![Information of one provider](assets/api/id-provider.png)

---

## Features

- Incremental extraction strategy
- Modular ETL architecture
- Star Schema data model
- PostgreSQL data warehouse
- Dockerized deployment
- Automated GitHub Actions workflow
- Logging
- Data quality validation

---

## Getting Started

Clone the repository:

```bash
git clone https://github.com/bryanmg20/secop2-etl-pipeline.git
cd secop2-etl-pipeline
```

Create a virtual environment (Python 3.12) and install the dependencies:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt   # or requirements.txt for runtime only
```

Create a `.env` file from the provided template:

```bash
cp .env.example .env
```

Update the environment variables with your own configuration (see the comments in `.env.example`).

Start PostgreSQL:

```bash
docker compose up -d
```

### Initial Load

Run the pipeline in **initial mode** to populate an empty database with all available records.

```bash
python main.py --mode initial
```

### Incremental Load

After the initial load, run the pipeline in **incremental mode** to ingest only newly published records.

```bash
python main.py --mode incremental
```

### Running the Tests

The transform tests for `entity` need a PostgreSQL database with the schema and a small seed:

```bash
psql -h localhost -U <user> -d <db> -f sql/schema.sql
psql -h localhost -U <user> -d <db> -f tests/fixtures/seed.sql
ruff check .
pytest
```

The same steps run in CI on every pull request (`.github/workflows/ci.yml`).

### Pre-commit Hooks

Lint and format checks run automatically before each commit:

```bash
pre-commit install          # once per clone
pre-commit run --all-files  # optional: check the whole repo
```

### Running the API

```bash
uvicorn api.main:app --reload
```

---

## Documentation

- [Roadmap](docs/ROADMAP.md)
- [Architecture](docs/architecture.md)
- [Data Dictionary](docs/data_dictionary.md)
- [Data Quality Report](docs/data-quality.md)
- [Data Modeling](assets/database_model.png)

## API Documentation

The API is available through FastAPI and can be explored interactively at:

- `/docs` for Swagger UI
- `/redoc` for ReDoc

Endpoints:

| Group | Endpoint | Description |
|-------|----------|-------------|
| General | `GET /health` | API and database health check |
| General | `GET /stats` | General metrics of the loaded data |
| Contracts | `GET /contracts/` | List contracts (paginated) |
| Contracts | `GET /contracts/search?q=` | Free-text search |
| Contracts | `GET /contracts/filter` | Filter by state, type, method, year, department, value range… |
| Contracts | `GET /contracts/{id_contract}` | Contract detail |
| Contracts | `GET /contracts/entity/{nit_entity}` | Contracts of an entity |
| Contracts | `GET /contracts/provider/{nit_cc_provider}` | Contracts of a provider |
| Rankings | `GET /contracts/top-providers`, `/top-entities`, `/by-department`, `/by-year` | Aggregated rankings |
| Actors | `GET /search/entity`, `GET /search/provider` | Search entities and providers |
| Actors | `GET /entity/{id_entity}`, `GET /provider/{id_provider}` | Entity / provider profile |

Example usage:

```bash
curl "http://localhost:8000/contracts/?limit=10&offset=0"
curl "http://localhost:8000/contracts/filter?contract_type=Prestaci%C3%B3n%20de%20servicios&year=2024"
curl "http://localhost:8000/health"
```
