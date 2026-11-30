# ABP-03: Hybrid Cloud Analytics & AI Lakehouse Blueprint

## Context
This blueprint defines how enterprise operational data and streaming events are consolidated into a governed Lakehouse platform to support BI reporting, regulatory analytics, and machine learning feature engineering without impacting OLTP databases.

## Core Components
- **Batch & Streaming Ingestion Connectors:** Pipelines pulling daily snapshots from relational databases and real-time events from the Kafka event backbone.
- **Bronze Zone (Raw Storage):** Immutable object storage landing zone preserving raw source payloads in Parquet or JSON partitioned by ingestion date.
- **Silver Zone (Curated & Cleansed):** Standardized Delta Lake / Apache Iceberg tables with deduplication, schema enforcement, and data quality checks.
- **Gold Zone (Domain Data Products):** Aggregated star-schema marts and ML feature tables optimized for low-latency SQL and model training.
- **Unified Data Catalog & Governance:** Centralized metadata catalog managing column-level lineage, PII classification tags, and role-based/attribute-based access controls (RBAC/ABAC).

## Data Flow
1. Operational data lands in the Bronze Zone via scheduled CDC batch jobs (every 15 minutes) or streaming micro-batches from Kafka topics.
2. Automated transformation pipelines cleanse, standardize timestamps, and merge records into ACID-compliant Silver tables.
3. Data quality gates validate completeness and referential rules; records failing quality checks are quarantined with alerts to data stewards.
4. Domain teams publish certified Gold data products registered in the Unified Data Catalog for BI tools and AI/ML workbench consumers.

## Security & Compliance
- **Fine-Grained Access Control:** Dynamic data masking and row-level security are enforced at the catalog layer based on user AD/Entra ID security groups.
- **Data Residency & Sovereignty:** All storage buckets and compute clusters are pinned to approved Canadian cloud regions (`ca-central-1` / `Canada Central`).
- **Auditability:** Time-travel queries (30-day retention) and full read/write audit logs support regulatory reproducibility.

## Trade-offs
- **Storage Duplication:** Maintaining Bronze, Silver, and Gold tiers increases object storage footprint by roughly 2.2x–2.5x compared to raw source size.
- **Pipeline Latency vs. Cost:** Near-real-time micro-batching in Silver/Gold increases compute cluster costs compared to hourly or overnight batch schedules.