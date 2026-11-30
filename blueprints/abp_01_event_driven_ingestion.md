# ABP-01: Event-Driven Real-Time Ingestion Blueprint

## Context
This blueprint defines the standard architecture for ingesting high-throughput operational events from core transactional systems into downstream consumers without tight point-to-point coupling. It applies to domains requiring near-real-time state propagation, audit trails, and decoupled event processing.

## Core Components
- **Event Producers:** Core domain microservices emitting immutable domain events in JSON or Avro format using the Outbox Pattern.
- **Schema Registry:** Centralized schema governance service enforcing backward-compatible Avro/JSON schemas before events are published.
- **Distributed Event Broker:** Partitioned streaming platform (e.g., Apache Kafka or Azure Event Hubs) retaining events for 7 days across 3 availability zones.
- **Stream Processors:** Stateless consumer groups performing enrichment, deduplication, and routing.
- **Dead-Letter Queue (DLQ):** Dedicated error topic capturing malformed payloads or poison messages after 3 retry attempts.

## Data Flow
1. A producer commits a business transaction and writes an event record to its local database outbox table within the same ACID transaction.
2. A Change Data Capture (CDC) relay polls the outbox table and validates the payload against the Schema Registry.
3. Validated events are published to partitioned topics keyed by `entity_id` to preserve ordering per entity.
4. Downstream consumers read events independently at their own pace, committing offsets only after idempotent processing succeeds.
5. Failed messages exceeding retry thresholds are routed to the DLQ with original headers and error metadata for operator triage.

## Security & Compliance
- **Transport & Encryption:** All broker connections enforce TLS 1.3 in transit and AES-256 encryption at rest using customer-managed keys (CMK).
- **Authentication & Authorization:** Producers and consumers authenticate via mTLS or OAuth 2.0 client credentials, restricted by topic-level ACLs (least privilege).
- **PII Handling:** Sensitive fields (such as account numbers or SSNs) must be tokenized at the producer edge before publishing to shared topics.

## Trade-offs
- **Eventual Consistency:** Downstream read models lag behind the primary write store by tens to hundreds of milliseconds.
- **Operational Complexity:** Requires schema evolution discipline, consumer lag monitoring, and replay runbooks compared to synchronous REST calls.