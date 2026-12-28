# Market Data Platform

An end-to-end data platform on Google Cloud for ingesting historical and incremental hourly market data, transforming it into validated datasets, and serving analytics and research.

**Python · SQL · GCS · BigQuery · dbt · Airflow · Docker · Terraform · GitHub Actions**

## Project highlights

- Incremental Python ingestion from the Binance REST API, with historical backfills, retries, and duplicate-free reprocessing.
- 10 dbt models across staging, intermediate, and mart layers, including 87 automated data-quality tests in the May 2026 validation run.
- Airflow orchestration for ingestion, loading, transformation, quality checks, and recovery.
- Terraform-managed GCP infrastructure, keyless CI authentication, and explicit BigQuery cost limits.
- Curated BigQuery serving views for Looker Studio dashboards and downstream research.

## Architecture

```mermaid
flowchart LR
    A[Binance REST API] --> B[Python ingestion]
    B --> C[GCS · raw Parquet]
    C --> D[BigQuery · raw]
    D --> E[dbt · staging]
    E --> F[dbt · intermediate]
    F --> G[dbt · marts]
    G --> H[Serving views]
    H --> I[Looker Studio]
    H --> J[ML and research]
```

| Supporting component | Responsibility |
| --- | --- |
| Airflow | Scheduling, dependencies, retries, and validation |
| Docker Compose | Reproducible local orchestration environment |
| Terraform | GCS, BigQuery, IAM, and infrastructure configuration |
| GitHub Actions | Code checks, isolated dbt validation, and Terraform planning |

See the [architecture](ARCHITECTURE.md) and [design decisions](DECISIONS.md) for implementation details.

## Validated analytics output

The end-to-end validation used a controlled historical BTC/USDT backfill. The serving marts expose prices, hourly returns, rolling volatility, daily summaries, and pipeline status. Raw and feature-mart row counts matched, the return and rolling-window checks passed, and the warehouse models were validated with automated dbt tests.

See the [documented end-to-end validation](docs/phase_4_orchestration.md#final-validated-state) and [serving dashboard](docs/serving_dashboard.md) for concrete results.

## Local quick start

Python 3.11 is used in CI. The following checks run without Google Cloud authentication or provisioning:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt

# Use placeholder identifiers for offline validation.
make lint test dbt-parse sql-lint PROJECT_ID=portfolio-demo RAW_BUCKET=portfolio-demo-raw
```

Optional infrastructure and container configuration checks require Terraform and Docker Compose:

```bash
make terraform-check
test -f .env || cp .env.example .env
make docker-check
```

For the end-to-end cloud workflow, configure your own GCP project, storage bucket, and credentials, then follow the [Airflow runbook](docs/phase_4_orchestration.md) and [infrastructure setup](ARCHITECTURE.md). Cloud-running targets are separate from the local checks.

## Engineering decisions

- **Incremental, recoverable ingestion.** Partitioned Parquet storage, watermarks, explicit backfill windows, and deduplication make loads repeatable.
- **Reliable warehouse models.** SQL transformations enforce schema, uniqueness, relationships, continuity, and market-data quality rules.
- **Controlled release checks.** GitHub Actions runs lint, tests, dbt parse, SQL lint, Terraform validation, and Docker Compose configuration checks. Cloud dbt builds use an isolated CI dataset and run only on manual dispatch from main; Terraform applies are not automated.
- **Secure and cost-aware infrastructure.** Workload Identity Federation avoids committed service-account keys, with bounded BigQuery query costs and local Airflow orchestration.

## Repository map

```text
ingestion/           Python ingestion
warehouse/           BigQuery loading, validation, consumption queries
dbt/                 SQL models, tests, and profiles
orchestration/       Airflow DAGs
infra/terraform/     Google Cloud infrastructure
docker/              Airflow container setup
tests/               Python unit and pipeline tests
docs/                Runbooks, operational checks, and design notes
```

More: [dbt layer](docs/phase_3_dbt_layer.md) · [data SLA](docs/data_sla.md) · [observability](docs/observability.md) · [CI/CD](docs/ci_cd_notes.md) · [research integration](docs/trading_v2_integration.md).
