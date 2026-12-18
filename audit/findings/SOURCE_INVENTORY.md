# Source inventory

A.1 establishes identities and A.2 qualifies their use. Paths resolve at the extraction checkout in [the manifest](EXTRACTION_MANIFEST.md). Audit dates are in 2026. The roadmap extends into 2027. Complete means accepted B.1 extraction, with the S02 condition closed through [PR #16](SUPERVISOR_REVIEW.md#pr-16-integration). See [final supervisor acceptance](SUPERVISOR_REVIEW.md#final-supervisor-acceptance-of-continuations-06-10). Later evidence qualifies only the claims it covers.

| ID | Source and purpose | B.1 | Historical scope, limits and possible supersession |
|---|---|---|---|
| S01 | Cross-service architecture · `audit/cross-service-architecture&deployment-integration.md` | Complete | 9 Oct saga and deployment audit. 6 Dec follow-up at bca7938bd57c488d16ad5b49e9978aeae0cee87f and S02 qualify earlier Order outbox claims. Local persistence alone cannot prove dispatch. |
| S02 | Order Service · `audit/order-service.md` | Complete | 13 Oct audit with successive implementation and recovery checkpoints. Use each ledger section’s baseline. Compare December updates and #8–#10 for remaining publication evidence. |
| S03 | Payment Service · `audit/payment-service.md` | Complete | Undated here. Business identity, DB/Kafka consistency and failure scenarios include proposals. Compare S01 December compatibility updates. |
| S04 | Inventory Service · `audit/inventory-service.md` | Complete | Phase 0 reservation, locking and claims. S01 and #11 refine risks. Runtime hypotheses remain unproven. |
| S05 | Notification Service · `audit/notification-service.md` | Complete | 3 Oct subscriptions and retries. December AI-001-05 revisits N-01 only. |
| S06 | Infrastructure and Kafka · `audit/infrastructure&kafka-integration.md` | Complete | 8 Oct provisioning, profiles and topics. Runtime checks pending in audit. Compare S01 compatibility and S02 recovery scope. |
| S07 | Shared Events · `audit/shared-events.md` | Complete | Contract versions and topology. Recompilation is historical. Compare S01 and S06 for wire compatibility. |
| S08 | API Gateway · `audit/api-gateway.md` | Complete | 5 Oct routing and readiness. Authentication planned. S01 adds deployment context. |
| S09 | Eureka Server · `audit/eureka-server.md` | Complete | 6 Oct discovery and health. S01 overlaps without establishing closure. |
| S10 | Observability · `audit/observability.md` | Complete | 7 Oct metrics, tracing and alerts. Deferred tooling lacks comprehensive later closure evidence. Compare S12 plans. |
| S11 | Repository and build · `audit/repository&build.md` | Complete | Build ownership and operational history. Root mvnw and mvnw.cmd supersede the missing-wrapper observation. Upgrade deferred. |
| S12 | System improvement roadmap · `SYSTEM_IMPROVE_ROADMAP.md` | Complete | Phase 0 and future work. December Order revisions overlap S02. Checklists and ADR proposals cannot establish approval. |

## Candidate coverage

P.2B imported the five complete groups without extracting new sources. S01, S07 and S11 share Continuation 01. S02 uses Continuation 02 and S03 uses Continuation 03. See [batch hashes and counts](EXTRACTION_MANIFEST.md). [PR #13 integration](SUPERVISOR_REVIEW.md#continuation-04-integration-confirmation) closed persistence verification for those five groups.

At PR #14, seven groups (S01-S05, S07, S11) are accepted and integrated with 629 occurrences, E/O/D 136/373/120, 514 approved classifications and 115 conditional S02 nulls. See [integration closure](SUPERVISOR_REVIEW.md#pr-14-integration-closure). Canonical findings 0.

S06 (154), S08 (87), S09 (109), S10 (114) and S12 (576) are each `ACCEPTED_WITH_DOCUMENTED_NON_BLOCKING_LIMITATIONS`. At final extraction these 1,040 occurrences awaited integration. [PR #15](SUPERVISOR_REVIEW.md#pr-15-integration) brought integration to 12/12 historically accepted groups and 1,669 occurrences. The [accepted S02 amendments](SUPERVISOR_REVIEW.md#s02-acceptance) are integrated with unchanged source coverage.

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

## S05 section coverage

audit/notification-service.md at 11269b8bbbbf59f18d7c226690d465df86be5090. Working CRLF 32111 bytes SHA-256 FF6A34EA79007D2B4008EBB61220A09F51D2A2A7FBB5827F58E85C941D37382A. Committed LF 30858 bytes SHA-256 B69997E1859BC22668F5B8AAF5E6DC72E5BA4A4154B1BC96CE6DAA000E1C9294. Only CRLF conversion differs.

Phase 0, 03 October 2026 (1-8). Only AI-001-05 / N-01 has a 6 December 2026 checkpoint (165-171). No audit revision supplied. All 86 heading intervals appear in the [register](evidence/B1-continuation-05.txt) lines 7-92 with intersecting IDs. Count each register row once across headings. File inventory, headings, priorities, introductions and audit completion supply context. No separate test results or supplementary tables appear.

| Audit lines | Scope | Raw suffixes |
|---|---|---|
| 1-41 | Scope | 001-003 |
| 42-76 | Architecture | 004-014 |
| 77-122 | Strengths | 015-019 |
| 123-946 | Findings and December update | 020-089 |
| 947-989 | Target | 090 |
| 990-1030 | Domain proposal | 091 |
| 1031-1067 | Later frontend | 092-095 |
| 1068-1091 | Priorities | 096-105 |
| 1092-1167 | System findings | 106-112 |
| 1168-1187 | Scope limits | 113-123 |
| 1188-1239 | Conclusion | 124-136 |
| 1240-1253 | Next stage | 137 |

## S06 section coverage

Phase 0, 8 October 2026. Supplied files only. 309 lines, 21 headings, 20 explicit context lines. Register lines 48-201. See [heading ranges, context and occurrences](evidence/B1-continuation-06.txt).

## S08 section coverage

Phase 0, 5 October 2026. Audit complete, Phase 1 actions prospective. 458 lines, 47 headings, 11 explicit context lines. Register lines 65-151. See [heading ranges, context and occurrences](evidence/B1-continuation-07.txt).

## S09 section coverage

Phase 0, 6 October 2026. Standalone local registry. 1045 lines, 76 headings, 23 explicit context lines. Register lines 106-214. See [heading ranges, context and occurrences](evidence/B1-continuation-08.txt).

## S10 section coverage

Phase 0, 7 October 2026. Phase 1 proposals and local choices. 622 lines, 81 headings, 6 explicit context lines. Register lines 94-207. See [heading ranges, context and occurrences](evidence/B1-continuation-09.txt).

## S12 section coverage

Roadmap timeline 1 October 2026 to 28 February 2027. Order changes at 6e8adc332dc6b2ec396f3f3d362e8d4b78878998 on 6 December 2026. 1423 lines, 74 headings, 56 explicit context lines. Register lines 137-712. See [heading ranges, context and occurrences](evidence/B1-continuation-10.txt).
