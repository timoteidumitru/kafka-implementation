# P3C-DRAFT-2 working notes

**Provisional, non-authoritative.** These notes alone bind draft ordinals.
They expire with this draft. See [review](../REVIEW.md#p3c-draft-2) and the
[frozen input](../CONSOLIDATION_MANIFEST.md#frozen-pilot-input). The only
companion is [fragments.json](fragments.json), UTF-8 without BOM, LF with
final newline. Its wrapper marks status, review and contract version.
It is deliberately outside the final file grammar.

## Reading the bindings

All array offsets are zero-based. Each row below binds one local ordinal
(first column, decimal starting at 1) to exactly one recordFragments offset.
The last column gives the comparison boundary. Read it with assertion, scope,
significance, historical positions and incoming rationales. No inferred links.
In the second table E selects entryFragments and L selects recordFragments.
For each owner offset read the destination list left to right, one ordinal
per edges or links offset starting at zero. Owners without children have
no row. No sorting by raw ID. The frozen order is significant.

Every E binding selects historical[accountIndex] of that destination. A prior,
if present, selects a separate displaced slot there. Every L binding is outgoing
from the record at the owner offset. For SUPERSEDES each accounts pair binds
later in the owner and earlier in the destination. Array indices live only
in the fragment. No account lookup by date. The binding and its indexed
fragment together specify the entire endpoint.

For authorised materialisation after independent review, substitute the
approved allocation bijection at Record.id and each Edge.target and Link.target.
These are the only deferred item fields. Put symmetric links on the lower
permanent number, preserving scope and evidence. Preserve all account slots,
pairs, raw selectors and edge metadata. Replace the working wrapper with
reviewed schemaVersion, review and records or per-source coverage envelopes
under the contract naming rules. Recheck allocation history, identity syntax,
uniqueness, ownership, files, review authority and the complete final schema.
No ordinal belongs in that output. No allocation or acceptance is implied.

## Record bindings

| Ordinal | Offset | Comparison boundary |
|---:|---:|---|
| 1 | 0 | Order committed lifecycle state and publication intent together. |
| 2 | 1 | Order lacked automatic invocation of the claim-to-relay path. |
| 3 | 2 | Order lifecycle changes lacked atomic publication intent. |
| 4 | 3 | The October audit also reported missing outboxes beyond Order. |
| 5 | 4 | Introduce durable coupling for publishing services. |
| 6 | 5 | A normal fallback return may hide a listener failure. |
| 7 | 6 | Assign one owner for listener retries. |
| 8 | 7 | Request identity lacked a trust basis for public use. |
| 9 | 8 | When should identity, JWT and authorisation enter scope? |
| 10 | 9 | Test each concrete event route. |
| 11 | 10 | Test consumer recovery. |
| 12 | 11 | Test publisher failure paths. |
| 13 | 12 | Order bounded claim acquisition. |
| 14 | 13 | Order could publish an already claimed event. |
| 15 | 14 | Order fenced publication callbacks. |
| 16 | 15 | Order scheduled expired lease recovery. |
| 17 | 16 | The reported dispatch stall lacked runtime reproduction. |
| 18 | 17 | Integrated automatic Order publication with correct identity, routing and transaction sequencing remained unproved. |
| 19 | 18 | Integrated evidence for publication limits remained outstanding. |
| 20 | 19 | Durable recovery and retry eligibility for unpublished Order intent remained unproved. |
| 21 | 20 | Integrated evidence for worker contention remained outstanding. |
| 22 | 21 | Integrated evidence for late completion remained outstanding. |
| 23 | 22 | Integrated evidence for ambiguous acknowledgements remained outstanding. |
| 24 | 23 | Unchanged replay could reproduce a terminal contradiction. |
| 25 | 24 | Future Payment completion could be invisible to Order. |
| 26 | 25 | Test duplicate event ID. |
| 27 | 26 | Test Payment business uniqueness for distinct event IDs on one order. |
| 28 | 27 | Test Payment transitions. |
| 29 | 28 | Test pre-commit failure. |
| 30 | 29 | Test post-provider failure. |
| 31 | 30 | Test Kafka retry. |
| 32 | 31 | Test DLT recovery. |
| 33 | 32 | Test outbox publication. |
| 34 | 33 | Test concurrent duplicates. |
| 35 | 34 | Include a real provider in initial Phase 1 or defer it? |
| 36 | 35 | Inventory had an InventoryItem aggregate. |
| 37 | 36 | Inventory encapsulated reservation behaviour. |
| 38 | 37 | Inventory used transactional stock mutation. |
| 39 | 38 | Inventory used database locking. |
| 40 | 39 | Inventory persisted processed event IDs. |
| 41 | 40 | Inventory had Kafka publication capability. |
| 42 | 41 | Inventory had retry and dead-letter foundations. |
| 43 | 42 | Inventory included observability support. |
| 44 | 43 | A premature marker may suppress Inventory recovery. |
| 45 | 44 | Should Inventory commit marker, stock and intent together before relay? |
| 46 | 45 | Inventory DLT compatible partition counts required verification. |
| 47 | 46 | Inventory DLT retention required verification. |
| 48 | 47 | Inventory DLT monitoring required verification. |
| 49 | 48 | Inventory DLT documented recovery required verification. |
| 50 | 49 | Inventory DLT explicit topic provisioning required verification. |
| 51 | 50 | When should in-app delivery be integrated? |
| 52 | 51 | Notification lacked a durable delivery subsystem. |
| 53 | 52 | Notification could consume unrelated traffic or receive nothing. |
| 54 | 53 | Loading of Notification application-resilience.yml was unproved. |
| 55 | 54 | MySQL lacked a data volume. |
| 56 | 55 | Notification subscribed to obsolete names. |
| 57 | 56 | Notification targeted an unprovisioned DLQ. |
| 58 | 57 | Order lacked required DLT provisioning. |
| 59 | 58 | Inventory lacked required DLT provisioning. |
| 60 | 59 | Order did not observe asynchronous send completion. |
| 61 | 60 | Payment did not observe asynchronous send completion. |
| 62 | 61 | Inventory did not observe asynchronous send completion. |
| 63 | 62 | Notification did not observe asynchronous send completion. |
| 64 | 63 | INF-22 reported a Order listener fallback that logged and returned. |
| 65 | 64 | INF-31 reported a Inventory publisher fallback that logged and returned. |
| 66 | 65 | Custom factories may ignore spring.kafka settings. |
| 67 | 66 | A shared database account exceeded service boundaries. |
| 68 | 67 | Type dispatch conventions differed across services. |
| 69 | 68 | Integration evidence for concrete type dispatch was missing. |
| 70 | 69 | Allow documented local compromises under distinct production requirements? |
| 71 | 70 | Order fallback could make failure look successful. |
| 72 | 71 | Use Spring Kafka recovery for retryable Order failures. |
| 73 | 72 | When should P1-17 infrastructure options enter implementation scope? |
| 74 | 73 | EventMetadataFactory stopped automatic upstream version inheritance. |
| 75 | 74 | Contract-owned versions were inconsistent. |
| 76 | 75 | The value of EventType remained unclear. |
| 77 | 76 | Standardise version declarations now or after topology review? |
| 78 | 77 | Gateway selected Docker in base configuration. |
| 79 | 78 | Select Gateway profiles externally. |
| 80 | 79 | A proxy address could replace the client rate-limit key. |
| 81 | 80 | Untrusted forwarded addresses could misidentify callers. |
| 82 | 81 | Define production client IP resolution. |
| 83 | 82 | Which identity controls should the Gateway own? |
| 84 | 83 | Separate logical observability ownership from platform Compose grouping? |
| 85 | 84 | Eureka needed work on configuration ownership. |
| 86 | 85 | Eureka needed work on environment separation. |
| 87 | 86 | Eureka needed work on dependency standardisation. |
| 88 | 87 | Eureka needed work on container hardening. |
| 89 | 88 | Should Eureka share the tracing and metrics stack of other runtime modules or use dependencies tailored to registry needs? |
| 90 | 89 | Eureka needed work on local versus HA documentation. |
| 91 | 90 | Should Eureka imitate business service layers? |
| 92 | 91 | Standardise child parent declarations. |
| 93 | 92 | Eureka policy evidence missing for lease renewal. |
| 94 | 93 | Eureka policy evidence missing for lease expiration. |
| 95 | 94 | Eureka policy evidence missing for eviction. |
| 96 | 95 | Eureka policy evidence missing for self-preservation. |
| 97 | 96 | Eureka policy evidence missing for registry caching. |
| 98 | 97 | Eureka policy evidence missing for peer replication. |
| 99 | 98 | Eureka policy evidence missing for startup. |
| 100 | 99 | Retain minimal local settings or import production tuning? |
| 101 | 100 | Monitoring components lacked a coherent architecture. |
| 102 | 101 | Adopt a common model across metrics, traces, logs and alerts? |
| 103 | 102 | Order resilience profile loading was unproved. |
| 104 | 103 | Payment resilience profile loading was unproved. |
| 105 | 104 | Inventory resilience profile loading was unproved. |
| 106 | 105 | Declared resilience policies might be inactive. |
| 107 | 106 | Make resilience configuration loading explicit. |
| 108 | 107 | When is a MySQL exporter warranted? |
| 109 | 108 | The Maven reactor provided a clear module boundary. |
| 110 | 109 | Notification base package naming diverged. |
| 111 | 110 | Shared serialization ownership remained unverified. |
| 112 | 111 | Decide dependency and platform upgrades now or later? |
| 113 | 112 | Use a transactional outbox for critical publication paths? |
| 114 | 113 | When should further cloud infrastructure be evaluated? |

## Relationship bindings

| Array | Owner offset | Destination ordinals in child order |
|---|---:|---|
| E | 0 | 1, 1, 2, 18 |
| E | 1 | 3, 4, 5, 1 |
| E | 2 | 6, 7 |
| E | 3 | 8, 9, 9 |
| E | 4 | 10, 11, 12 |
| E | 5 | 1, 3, 1 |
| E | 6 | 13, 14, 15, 16, 2, 17, 18 |
| E | 7 | 18, 18, 18, 18, 19, 20, 20, 20, 21, 22, 23 |
| E | 8 | 24 |
| E | 9 | 25 |
| E | 11 | 26, 27, 27, 28, 29, 30, 31, 32, 33, 34 |
| E | 12 | 35, 35 |
| E | 13 | 36, 37, 38, 39, 40, 41, 42, 43 |
| E | 14 | 44 |
| E | 15 | 45 |
| E | 16 | 46, 47, 48, 49, 50 |
| E | 17 | 51, 51 |
| E | 18 | 52 |
| E | 19 | 53 |
| E | 20 | 54 |
| E | 21 | 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69 |
| E | 22 | 70 |
| E | 23 | 71, 72 |
| E | 24 | 73, 73, 73, 73, 73, 73, 73, 73, 73, 73 |
| E | 25 | 74, 74 |
| E | 26 | 75 |
| E | 27 | 76 |
| E | 28 | 77, 77 |
| E | 29 | 78, 79 |
| E | 30 | 80, 81, 82 |
| E | 31 | 83, 83 |
| E | 32 | 84 |
| E | 33 | 85, 86, 87, 88, 89, 90 |
| E | 34 | 91 |
| E | 35 | 92 |
| E | 36 | 93, 94, 95, 96, 97, 98, 99, 100 |
| E | 37 | 101 |
| E | 38 | 102 |
| E | 39 | 54, 103, 104, 105, 106, 107 |
| E | 40 | 108, 108 |
| E | 41 | 109 |
| E | 42 | 110 |
| E | 43 | 111 |
| E | 44 | 112, 112 |
| E | 46 | 18, 2 |
| E | 47 | 113 |
| E | 48 | 114, 114 |
| L | 0 | 3 |
| L | 4 | 113 |
| L | 5 | 64 |
| L | 8 | 83 |
| L | 9 | 18, 69 |
| L | 11 | 23 |
| L | 14 | 60 |
| L | 17 | 2 |
| L | 43 | 40, 38 |
| L | 44 | 113 |
| L | 49 | 42, 59 |
| L | 52 | 56 |
| L | 57 | 59 |
| L | 70 | 6 |
| L | 71 | 7 |
| L | 74 | 77, 74 |
| L | 83 | 102 |

## Identity and dependence decisions

- Reuse requires the same owner, failure or control, and assessment boundary.
  The two October descriptions of the Order dual write share one question.
  Keep the scoped December carry-forward of the local remedy with the matrix
  correction. The older deficiency remains readable. Its two historical
  accounts are displaced by both later accounts for local writes only.
  Reconciliation dates describe ledger checkpoints, not deployment dates.
  Keep the other publishers separate. No forced ordering within a date.
- A dispatch inspection, a reproduction attempt and an integrated success
  test answer different questions. The roadmap repeats the open proof.
  Retain independent failure conditions within the single acceptance harness.
  Check issue direction through A.2 lines 45–51. Issue #12 supplies governance
  context alone. Never count issue associations as technical corroboration.
- One Inventory summary describes separate controls with different limits.
  The skipped-redelivery sequence is one conditional path. The shared
  payment DLT has distinct consuming owners. A local safeguard cannot
  establish the later design proposal, delivery, or concurrency safety.
- Payment tests separate by oracle, with scenario and expected result together. Provider timing and future
  persistence have different preconditions. An annotation with no effective
  wiring evidence leaves an inference for review, without a new defect.
- Reuse the Notification activation question across the two reports. Keep
  other applications distinct because activation can differ. Likewise
  separate publisher outcomes and Eureka timing policies by independent
  failure conditions. Eureka Server and Eureka refer to the same registry.
  Gateway placement, observability responsibilities and registry behaviour
  remain separate. A shared diagram or sequencing gate can be one choice
  when its parts are steps or examples rather than independent controls.
- SUPPORTS on a timing proposal captures the inferred choice. The companion
  deferral edge preserves what was postponed. Likewise a positive correction
  and its scope of change can select the same clause. No such pair adds a
  second observation. The build naming change remains possible supersession.
- ORIGINAL denotes the primary historical statement for that proposition.
  The register carries it, never a second observation. DERIVED identifies
  summaries with traceable underlying sections. Treat shared configurations,
  Order ledger and follow-ups, infrastructure and cross-service restatements
  as dependent families even across dates. Independent acquisition is unproved
  throughout. The broad inherited ME lists retain report-level limits, without
  asserting that every missing artifact is needed for every technical claim.
  Follow sourceReferences and originalFields._context for original labels,
  report legends, priorities and qualifications. Related IDs confer no support.

## P3C-DRAFT-1 to P3C-DRAFT-2

AI-0.5.6-B.2-P.3-C1, 17 December 2026. Read the left column only against
the previous draft. These are comparisons of working notes. No permanent
identity history or reservation arises. RF numbers below belong to B2-P3.
The two tables above alone bind this draft.

| Previous | Now | Finding and architectural boundary |
|---|---|---|
| `1–5` | 1–5 | RF-006 limits issue context on 1. Local coupling and dispatch stay distinct. |
| `6–7` | 6–7 | RF-004 separates possible listener bypass from the proposed retry policy, including targeted dependency protection. |
| `8–17` | 8–17 | RF-001/006 affect route overlap and issue context on 10. Other boundaries unchanged. |
| `18–21` | 18 | RF-001/006. One HTTP trace must connect original ID, order key, claim commit before send and acknowledgement-driven state. Keep 18 slots 0–2 and append 19–21 at slots 3–5. |
| `22` | 19 | RF-001/006. Batch and in-flight maxima measure resource safety independently of delivery. |
| `23–25` | 20 | RF-001/006. Failed send, restart and lease expiry test durable retry eligibility at slots 0–2 respectively. |
| `26–28` | 21–23 | RF-001/006. Competing claims test exclusive ownership, late callbacks test fencing and ambiguous sends test stable duplicate identity. |
| `29–31` | 24–26 | Unchanged, including repeated event ID. |
| `32–33` | 27 | RF-002. Payment parts 1 and 2 select slots 0 and 1. Distinct IDs for one order exercise the same business uniqueness rule that judges the outcome. |
| `34–49` | 28–43 | Unchanged, including concurrent duplicates at 34 and eight Inventory safeguards at 36–43. |
| `50` | 44 | RF-007. A surviving marker could suppress redelivery. Assigned-ID persistence and duplicate outcomes remain uncertain. Both qualifications of local controls survive. |
| `51–69` | 45–63 | Unchanged. |
| `70–71` | 64–65 | RF-005. Keep only reported propagation shortfalls as deficiencies. INF-22 listener and INF-31 publisher consequences retain R confidence. |
| `72–76` | 66–70 | Unchanged. |
| `77–78` | 71–72 | RF-004/005. The Order hypothesis and remedy still qualify 6 and 7 respectively. The reviewed listener correction leaves effective configuration open. |
| `79–83` | 73 | RF-008. P1-17 supplies one implementation gate. Proposal and deferral pairs occupy consecutive slots 0–9 in option order. Each TEXT names the option and each WHOLE carries the common deployment/SLO condition within that option’s scope. |
| `84–85` | 74–75 | RF-003. Declaration inconsistency limits the historical factory repair. |
| `86–94` | 76–84 | Unchanged, including the declaration timing question at 77. |
| `95–100` | 85–90 | RF-009. Six dependent summary slices trace to EU-04, EU-03, EU-01, EU-11, EU-13 and EU-14 respectively. At 89 the account and edge use PROPOSAL for the open dependency choice. |
| `101–123` | 91–113 | Unchanged, including seven separate registry policy checks at 93–99. |
| `124` | 114 | RF-008. Phase 6 delays evaluation until a genuine next problem emerges after deployment. This is separate from implementing P1-17 options. |

All 149 evidence edges retain their occurrence, child order, role and exact
selector. Account order within each former record is unchanged. Concatenate
slots in previous ordinal order for each combination above. The only basis
change is EU-13. Keep all 129 compound parts through the same slices, whole
arguments and entry explanations, including qualifying headings and limits.
The sole residual remains RAW-S03-081. RAW-S12-001 and RAW-S12-576 remain
targetless.

### Relationship and evidence review

- Remove all ten old 19–28 → 18 dependencies. Shared setup establishes no
  prerequisite between criteria. Keep 18 → 2 because positive automatic
  publication requires dispatch. The route overlap 10 → old 19 follows
  the ID/key clause to 18. The duplicate-send overlap 12 → old 28 follows
  ambiguity to 23. See S02 lines 164–170, S01 lines 215–219 and S12 lines
  563–566. At entry offsets 0, 4, 5, 6, 7 and 46, A.2 lines 47–51 ground
  historical #10 depending on #9. Lines 28 and 57 bound immediate decoding.
  These issue citations add no technical evidence.
- Reverse old 84 → 85 to 75 → 74 under S07 lines 25–33. Keep the overlap
  75 → 77 with lines 51–53. No other link changes meaning. No new link
  type or additional association. In particular 1 → 3 still displaces only
  local Order intent, pairing each of the October matrix and December
  follow-up with both earlier October accounts. Other publishers, relay
  delivery and automatic dispatch remain outside that displacement.
- Read S03 lines 1783–1807 with 337–370, 1670–1679 and 1850–1860.
  Read S04 lines 47–65 with A.2 lines 25–27 as context alone. No extra
  occurrence enters coverage.
- S01 line 110 preserves targeted circuit breakers. S06 lines 12, 15–22,
  76 and 85 separate described returns from possible effects. The summary
  and INF-22 share evidence, including for the overlap 6 → 64. S02 lines
  55–56, 157 and 182–186 qualify only the reviewed Order path.
- S06 line 261 and S12 lines 956–957 govern different actions. Eureka
  line 24 and its six cited sections share a single acquisition path.
  The summary adds no corroboration. EU-13 lines 618–640 ask which
  dependencies are appropriate. No uniformity or implementation decision
  follows.
