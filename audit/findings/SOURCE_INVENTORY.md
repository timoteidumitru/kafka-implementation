# Source inventory

A.1 establishes identities and A.2 qualifies their use. Paths resolve at the extraction checkout in [the manifest](EXTRACTION_MANIFEST.md). Dates below are in 2026. Complete means accepted B.1 extraction, including the S02 condition. Outstanding includes sources previously consulted for context. Later evidence qualifies only the claims it covers.

| ID | Source and purpose | B.1 | Historical scope, limits and possible supersession |
|---|---|---|---|
| S01 | Cross-service architecture · `audit/cross-service-architecture&deployment-integration.md` | Complete | 9 Oct saga and deployment audit. 6 Dec follow-up at bca7938bd57c488d16ad5b49e9978aeae0cee87f and S02 qualify earlier Order outbox claims. Local persistence alone cannot prove dispatch. |
| S02 | Order Service · `audit/order-service.md` | Complete | 13 Oct audit with successive implementation and recovery checkpoints. Use each ledger section’s baseline. Compare December updates and #8–#10 for remaining publication evidence. |
| S03 | Payment Service · `audit/payment-service.md` | Complete | Undated here. Business identity, DB/Kafka consistency and failure scenarios include proposals. Compare S01 December compatibility updates. |
| S04 | Inventory Service · `audit/inventory-service.md` | Outstanding | Phase 0 reservation, locking and claims. S01 and #11 refine risks. Runtime hypotheses remain unproven. |
| S05 | Notification Service · `audit/notification-service.md` | Outstanding | 3 Oct subscriptions and retries. December AI-001-05 revisits N-01 only. |
| S06 | Infrastructure and Kafka · `audit/infrastructure&kafka-integration.md` | Outstanding | 8 Oct provisioning, profiles and topics. Runtime checks pending in audit. Compare S01 compatibility and S02 recovery scope. |
| S07 | Shared Events · `audit/shared-events.md` | Complete | Contract versions and topology. Recompilation is historical. Compare S01 and S06 for wire compatibility. |
| S08 | API Gateway · `audit/api-gateway.md` | Outstanding | 5 Oct routing and readiness. Authentication planned. S01 adds deployment context. |
| S09 | Eureka Server · `audit/eureka-server.md` | Outstanding | 6 Oct discovery and health. S01 overlaps without establishing closure. |
| S10 | Observability · `audit/observability.md` | Outstanding | 7 Oct metrics, tracing and alerts. Deferred tooling lacks comprehensive later closure evidence. Compare S12 plans. |
| S11 | Repository and build · `audit/repository&build.md` | Complete | Build ownership and operational history. Root mvnw and mvnw.cmd supersede the missing-wrapper observation. Upgrade deferred. |
| S12 | System improvement roadmap · `SYSTEM_IMPROVE_ROADMAP.md` | Outstanding | Phase 0 and future work. December Order revisions overlap S02. Checklists and ADR proposals cannot establish approval. |

## Candidate coverage

P.2B imported the five complete groups without extracting new sources. S01, S07 and S11 share Continuation 01. S02 uses Continuation 02 and S03 uses Continuation 03. See [batch hashes and counts](EXTRACTION_MANIFEST.md). The seven outstanding groups remain outside the import. At the P.2B checkpoint independent post-import verification was pending. The supervisor has since accepted P.2B-R and P.2B-C-R. See [current dispositions](SUPERVISOR_REVIEW.md#component-review) for the P.2B-C2-I corrections awaiting independent review.

## Supporting references

S13 `README.md` and S14 `setup/docs/architecture.md` orient readers. S15a–c are `payment-service/diagram.md`, `inventory-service/diagram.md` and `notification-service/diagram.md`. Check diagrams against implementation. S16 records documentation reconciliation in 6e8adc3 merged via 4f9d431.

A.2 uses S17–S20 (#8 publication epic, #9 dispatch, #10 integrated proof, #11 Inventory investigation) and S21 (#12 governance acceptance, comment 7639188173). These historical mappings carry ME-04. S22a–g in A.1 index retired documents in Git history. They supply historical context only. Supporting references add no primary groups.
