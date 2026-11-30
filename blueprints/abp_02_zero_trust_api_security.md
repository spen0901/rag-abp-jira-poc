# ABP-02: Zero-Trust External & Partner API Security Blueprint

## Context
This blueprint establishes mandatory security controls for exposing internal business APIs to external mobile channels, web portals, and third-party partners. It eliminates implicit network trust and enforces identity, consent, and payload validation at every hop.

## Core Components
- **Web Application Firewall (WAF) & DDoS Edge:** Edge protection filtering OWASP Top 10 exploits, bot traffic, and volumetric attacks.
- **API Gateway:** Centralized policy enforcement point handling rate limiting, TLS termination, JWT validation, and request routing.
- **Identity Provider (IdP):** OAuth 2.1 and OpenID Connect (OIDC) authorization server issuing short-lived access tokens (5-minute TTL) and managing consent scopes.
- **Service Mesh (East-West):** Sidecar proxy layer enforcing mutual TLS (mTLS) and fine-grained service-to-service authorization inside the cluster.
- **Secrets & Key Vault:** Hardware Security Module (HSM)-backed vault managing signing keys, certificates, and rotation schedules.

## Data Flow
1. An external client initiates a request over TLS 1.3, passing through the WAF and arriving at the API Gateway.
2. For partner-facing APIs, the gateway validates the client's mTLS certificate bound to the OAuth access token (sender-constrained tokens / FAPI profile).
3. The API Gateway verifies the JWT signature against the IdP's JWKS endpoint, checks token expiry, and enforces scope-based access control.
4. Validated requests are forwarded over an internal mTLS Service Mesh tunnel to the target microservice, propagating a signed internal identity context header.
5. Every ingress and authorization decision is streamed asynchronously to the Security Information and Event Management (SIEM) platform.

## Security & Compliance
- **Token Hygiene:** Bearer tokens without sender-constraint are prohibited for high-risk partner APIs; refresh tokens require rotation on every use.
- **Rate Limiting & Quotas:** Enforced per client ID and IP at the API Gateway (default: 100 requests/second burst, 1,000 requests/minute sustained).
- **Zero Implicit Trust:** Internal network placement never bypasses mTLS or service-level authorization policies.

## Trade-offs
- **Added Latency:** Edge WAF, mTLS handshakes, and token introspection add roughly 10–25 ms of overhead per external API call.
- **Certificate Lifecycle Overhead:** Enforcing mTLS for external partners requires automated certificate onboarding and expiration alerting.