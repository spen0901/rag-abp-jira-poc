# ABP-REF-01: Event-Driven API & Integration Baseline Blueprint

## 1. Objective
Establish a standardized, reusable reference architecture for enterprise services that ingest domain events asynchronously and expose secure APIs to internal or partner consumers. It promotes loose coupling, reliable event delivery, centralized API governance, and auditable data flow.

## 2. Scope
- **In Scope:** Asynchronous domain event ingestion, schema governance, API gateway mediation for external/partner consumers, dead-letter error handling, and governed lakehouse analytics ingestion.
- **Out of Scope:** Detailed low-level application code, vendor-specific UI designs, and custom point-to-point batch file transfers outside approved integration patterns.

## 3. Assumptions
- Upstream domain services can emit state-change events alongside or immediately after local database commits.
- External and partner consumers connect over standard HTTPS/TLS endpoints and onboard through registered client identities.
- Approved cloud regions and enterprise identity/key-management services are available for deployment.

## 4. Constraints
- External/partner API traffic must pass through centralized edge and gateway policy enforcement rather than exposing internal microservices directly.
- Sensitive personally identifiable information (PII) cannot be written in cleartext to shared event topics or unmasked analytical landing zones.
- High-throughput event pipelines must balance near-real-time delivery against compute and storage cost guardrails.

## 5. Key Decisions
- **Outbox Pattern for Event Emission:** Producers write domain events to a local outbox table within the same ACID transaction as business state changes to prevent dual-write inconsistencies.
- **Partitioned Event Streaming with 7-Day Retention:** Events are published to partitioned topics retained for 7 days across 3 availability zones to support independent consumers and replay.
- **Sender-Constrained OAuth 2.1 / FAPI Tokens for Partner APIs:** High-trust partner APIs bind access tokens to client mTLS certificates and enforce short token lifetimes.
- **Dedicated Dead-Letter Queue (DLQ):** Messages failing after 3 retry attempts move to a DLQ with error metadata and correlation IDs for operator triage.

## 6. Solution Context

### 6.a Current State
Legacy integrations often rely on synchronous point-to-point calls or scheduled batch jobs, creating tight coupling between producers and consumers, uneven error visibility when downstream systems slow down, and inconsistent API security controls across teams.

```mermaid
flowchart LR
    Partner[External Partner / Client] -->|Direct HTTPS / Ad-hoc Auth| CoreApp[Core Domain Service]
    CoreApp -->|Synchronous REST Call| Billing[Billing Service]
    CoreApp -->|Synchronous REST Call| Notify[Notification Service]
    CoreApp -->|Nightly Batch File| LegacyDW[(Legacy Analytics DB)]
```

### 6.b Target State
Services publish immutable domain events to a governed event backbone, expose external/partner capabilities through a unified API Gateway with mTLS and OAuth/OIDC enforcement, route poison messages to a DLQ for controlled replay, and feed governed analytical storage in `ca-central-1`.

```mermaid
flowchart LR
    Partner[External Partner / Client] -->|TLS 1.3 + mTLS / OAuth 2.1| GW[API Gateway]
    GW -->|Validated Request| CoreApp[Core Domain Service]
    CoreApp -->|ACID Tx| Outbox[(Local DB + Outbox)]
    Outbox -->|CDC Relay| Registry[Schema Registry]
    Registry -->|Validated Event| Broker[[Partitioned Event Broker]]
    Broker --> Consumer[Stream Consumers]
    Consumer -->|After 3 Retries| DLQ[[Dead-Letter Queue]]
    Broker --> Lakehouse[(Governed Lakehouse - ca-central-1)]
```

## 7. Component Building Blocks
- **API Gateway:** Handles TLS 1.3 termination, JWT/token validation, rate limiting (100 req/s burst, 1,000 req/min sustained), and request routing.
- **Event Producer & Outbox Relay:** Domain service emitting JSON/Avro events via transactional outbox and Change Data Capture (CDC) polling.
- **Schema Registry:** Validates event payloads for schema compatibility prior to topic publication.
- **Distributed Event Broker:** Partitioned streaming backbone retaining events for 7 days across 3 availability zones.
- **Stream Consumer & DLQ:** Idempotent consumers committing offsets after processing, with failed payloads after 3 retries sent to a DLQ.

## 8. Data Architecture
- **Event Payloads & Partitioning:** Domain events use versioned JSON/Avro schemas partitioned by `entity_id` to preserve ordering per entity while enabling parallel consumption.
- **Lakehouse Zones:** Raw ingested records land in an immutable raw/bronze layer, move to cleansed/curated tables with schema enforcement, and feed governed analytical marts.
- **Data Residency & Retention:** Analytical storage and compute are pinned to `ca-central-1` (Canada Central), with 7-day broker retention and defined archival/retention policies on lakehouse tables.

## 9. Security Architecture
- **Transport & Storage Encryption:** TLS 1.3 enforced in transit; AES-256 encryption at rest managed via customer-managed keys (CMK).
- **Identity & Access Management:** OAuth 2.1 / OIDC authentication, mTLS for partner/service-to-service trust, and least-privilege topic ACLs or gateway scopes.
- **PII Protection & Audit Logging:** Tokenize or mask sensitive fields prior to shared event publication, and stream security/gateway audit events to centralized SIEM monitoring.

## 10. Annexure
- **Eventual Consistency Trade-off:** Asynchronous event streams introduce consumer lag (typically tens to hundreds of milliseconds or more under load), requiring idempotent consumers and replay runbooks.
- **Gateway & Security Overhead:** Edge inspection, mTLS handshakes, and token validation add request latency in exchange for centralized governance and zero-trust enforcement.