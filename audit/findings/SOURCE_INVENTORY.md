# Source inventory

A.1 establishes identities and A.2 qualifies their use. Paths resolve at the extraction checkout in [the manifest](EXTRACTION_MANIFEST.md). Dates below are in 2026. Complete means accepted B.1 extraction, including the S02 condition. Outstanding includes sources previously consulted for context. Later evidence qualifies only the claims it covers.

| ID | Source and purpose | B.1 | Historical scope, limits and possible supersession |
|---|---|---|---|
| S01 | Cross-service architecture · `audit/cross-service-architecture&deployment-integration.md` | Complete | 9 Oct saga and deployment audit. 6 Dec follow-up at bca7938bd57c488d16ad5b49e9978aeae0cee87f and S02 qualify earlier Order outbox claims. Local persistence alone cannot prove dispatch. |
| S02 | Order Service · `audit/order-service.md` | Complete | 13 Oct audit with successive implementation and recovery checkpoints. Use each ledger section’s baseline. Compare December updates and #8–#10 for remaining publication evidence. |
| S03 | Payment Service · `audit/payment-service.md` | Complete | Undated here. Business identity, DB/Kafka consistency and failure scenarios include proposals. Compare S01 December compatibility updates. |
| S04 | Inventory Service · `audit/inventory-service.md` | Accepted, awaiting integration | Phase 0 reservation, locking and claims. S01 and #11 refine risks. Runtime hypotheses remain unproven. |
| S05 | Notification Service · `audit/notification-service.md` | Outstanding | 3 Oct subscriptions and retries. December AI-001-05 revisits N-01 only. |
| S06 | Infrastructure and Kafka · `audit/infrastructure&kafka-integration.md` | Outstanding | 8 Oct provisioning, profiles and topics. Runtime checks pending in audit. Compare S01 compatibility and S02 recovery scope. |
| S07 | Shared Events · `audit/shared-events.md` | Complete | Contract versions and topology. Recompilation is historical. Compare S01 and S06 for wire compatibility. |
| S08 | API Gateway · `audit/api-gateway.md` | Outstanding | 5 Oct routing and readiness. Authentication planned. S01 adds deployment context. |
| S09 | Eureka Server · `audit/eureka-server.md` | Outstanding | 6 Oct discovery and health. S01 overlaps without establishing closure. |
| S10 | Observability · `audit/observability.md` | Outstanding | 7 Oct metrics, tracing and alerts. Deferred tooling lacks comprehensive later closure evidence. Compare S12 plans. |
| S11 | Repository and build · `audit/repository&build.md` | Complete | Build ownership and operational history. Root mvnw and mvnw.cmd supersede the missing-wrapper observation. Upgrade deferred. |
| S12 | System improvement roadmap · `SYSTEM_IMPROVE_ROADMAP.md` | Outstanding | Phase 0 and future work. December Order revisions overlap S02. Checklists and ADR proposals cannot establish approval. |

## Candidate coverage

P.2B imported the five complete groups without extracting new sources. S01, S07 and S11 share Continuation 01. S02 uses Continuation 02 and S03 uses Continuation 03. See [batch hashes and counts](EXTRACTION_MANIFEST.md). [PR #13 integration](SUPERVISOR_REVIEW.md#continuation-04-integration-confirmation) closed persistence verification for those five groups.

Five groups with 377 occurrences are integrated. S04 has 115 extracted, 115 persisted, 115 independently accepted, 115 supervisor-accepted and 0 integrated. The accepted candidate covers six groups and 492 occurrences (107 E / 301 O / 84 D, 377 approved non-null classifications and 115 conditional S02 nulls). Six outstanding groups are S05, S06, S08, S09, S10 and S12. Canonical findings 0.

## S04 section coverage

[Continuation 04](evidence/B1-continuation-04.txt) at 211dcf935534b82f27f4fda8f047df0cf82df0b4. Inclusive ranges include structural context. Suffixes identify RAW-S04 rows. Phase 0 Status records audit completion only.

| Audit lines | Heading | S04 suffixes | Rows |
|---|---|---|---:|
| 1–6 | # Inventory Service --- Architecture Audit | context | 0 |
| 7–17 | ## 1. Executive Summary | 001–002 | 2 |
| 18–32 | ## 2. Current Workflow | 003 | 1 |
| 33–46 | ## 3. KEEP --- Strong Foundations | 004–010 | 7 |
| 47–66 | ## 4. HIGH PRIORITY --- Idempotency Transaction Boundary | 011–012 | 2 |
| 67–73 | ### Phase 1 action | 013 | 1 |
| 74–86 | ## 5. HIGH PRIORITY --- DB/Kafka Dual Write | 014–015 | 2 |
| 87–103 | ### Phase 1 action --- Transactional Outbox | 016 | 1 |
| 104–121 | ## 6. HIGH PRIORITY --- Business vs Technical Failure | 017–018 | 2 |
| 122–128 | ### Phase 1 actions | 019–020 | 2 |
| 129–135 | ## 7. HIGH PRIORITY --- Retry Ownership | 021 | 1 |
| 136–141 | ### Phase 1 decision | 022 | 1 |
| 142–150 | ## 8. HIGH PRIORITY --- Circuit Breaker/Fallback Behaviour | 023–024 | 2 |
| 151–158 | ### Phase 1 actions | 025–027 | 3 |
| 159–173 | ## 9. CONCURRENCY --- Current Model | 028–029 | 2 |
| 174–180 | ### Important current correctness result | 030 | 1 |
| 181–196 | ## 10. Pessimistic + Optimistic Locking | 031 | 1 |
| 197–206 | ### Phase 1 action | 032–033 | 2 |
| 207–211 | ## 11. ThreadPoolBulkhead | 034 | 1 |
| 212–216 | ### Phase 1 action | 035 | 1 |
| 217–229 | ## 12. Kafka Ordering Does Not Serialize by Product | 036–037 | 2 |
| 230–236 | ## 13. Domain Invariant Improvements | 038–039 | 2 |
| 237–244 | ### Phase 1 actions | 040–042 | 3 |
| 245–250 | ## 14. Kafka Configuration Duplication | 043 | 1 |
| 251–255 | ### Phase 1 action | 044 | 1 |
| 256–265 | ## 15. Consumer Group Mismatch | 045 | 1 |
| 266–269 | ### Phase 1 action | 046 | 1 |
| 270–279 | ## 16. Bootstrap Server Mismatch | 047 | 1 |
| 280–284 | ### Phase 1 action | 048 | 1 |
| 285–289 | ## 17. Topic Configuration Duplication | 049 | 1 |
| 290–297 | ### Phase 1 action | 050–051 | 2 |
| 298–312 | ## 18. DLT Configuration | 052–054 | 3 |
| 313–323 | ## 19. Serialization | 055–057 | 3 |
| 324–328 | ## 20. Resilience Configuration Loading | 058 | 1 |
| 329–332 | ### Phase 1 action | 059 | 1 |
| 333–339 | ## 21. Observability | 060–061 | 2 |
| 340–347 | ## 22. Event Versioning | 062 | 1 |
| 348–352 | ### Phase 1 action | 063 | 1 |
| 353–394 | ## 23. Recommended Phase 1 Target Workflow | 064–066 | 3 |
| 395–396 | ## 24. Phase 1 Action Checklist | context | 0 |
| 397–410 | ### Priority 1 --- Reliability | 067–075 | 9 |
| 411–420 | ### Priority 2 --- Concurrency | 076–081 | 6 |
| 421–428 | ### Priority 3 --- Domain Model | 082–086 | 5 |
| 429–441 | ### Priority 4 --- Kafka / Configuration | 087–096 | 10 |
| 442–450 | ### Priority 5 --- Production Hardening | 097–102 | 6 |
| 451–452 | ## 25. Recommended Phase 1 Tests | context | 0 |
| 453–458 | ### Duplicate event | 103 | 1 |
| 459–464 | ### Concurrent duplicate event | 104 | 1 |
| 465–475 | ### Two orders, one unit | 105 | 1 |
| 476–482 | ### Failure after event claim | 106 | 1 |
| 483–487 | ### Kafka unavailable after DB mutation | 107 | 1 |
| 488–492 | ### Database unavailable | 108 | 1 |
| 493–516 | ## 26. Architecture Lessons | 109–113 | 5 |
| 517–570 | ## 27. Final Phase 0 Assessment | 114–115 | 2 |
| 571–576 | ## Phase 0 Status | context | 0 |

## Supporting references

S13 `README.md` and S14 `setup/docs/architecture.md` orient readers. S15a–c are `payment-service/diagram.md`, `inventory-service/diagram.md` and `notification-service/diagram.md`. Check diagrams against implementation. S16 records documentation reconciliation in 6e8adc3 merged via 4f9d431.

A.2 uses S17–S20 (#8 publication epic, #9 dispatch, #10 integrated proof, #11 Inventory investigation) and S21 (#12 governance acceptance, comment 7639188173). These historical mappings carry ME-04. S22a–g in A.1 index retired documents in Git history. They supply historical context only. Supporting references add no primary groups.
