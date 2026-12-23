# Consolidation manifest

## Input and historical C1 boundary

AI-0.5.6-B.2-P.2 uses canonical contract 1.0.0 and B.1 raw schema 1.0.0
at PR #16 merge e3a585c1967e5a41f3faca80c8f178e0b8f8045f,
tree 1b99040dba5856340c606da1a81346796da997a6.
See [integration evidence](../SUPERVISOR_REVIEW.md#pr-16-integration)
and [classification totals](../EXTRACTION_MANIFEST.md#pr-15-and-s02-normalisation).

S01 through S12 respectively contain 88, 115, 132, 115, 137, 154, 24, 87,
109, 114, 18 and 576 unique occurrences. Total 1,669 classified, zero nulls,
337 E / 1,105 O / 227 D. There are 492 nonempty compound arrays including
25 singletons, 1,887 parts and 2,114 explicit relatedRawIds references.

Contract 1.0.0 remains a pre-acceptance candidate after C1. Materialisation NOT_STARTED.
Processed 0/1,669, independently reviewed 0, accepted 0, unprocessed 1,669.
No relationships assessed, residual decisions recorded, reservations, records,
coverage or amendments. ME-01 through ME-05 remain OPEN. No pilot processing.
Stop here pending independent contract review and explicit supervisor authority.
First future input is RAW-S01-001, then follow table order left to right within
each group. No expansion beyond this list under pilot authority.

## Frozen pilot input

Purposive sample of 50. The nine required P.1 examples anchor comparisons
across early combined fields and later structured rows. S01/S02/S12 test
overlap across dates, S01/S06 and S05/S10 test dependence, S04/S11 protect
positive evidence, and S08/S09 expose Eureka versus Eureka Server aliases.
Selection implies no disposition or identity.

| Group | Count | Ordered raw IDs | Selection rationale |
|---|---:|---|---|
| S01 | 5 | RAW-S01-001, RAW-S01-025, RAW-S01-028, RAW-S01-034, RAW-S01-077 | Compare October dual write with scoped Order correction, fallback, identity deferral and route proof. |
| S02 | 4 | RAW-S02-012, RAW-S02-064, RAW-S02-066, RAW-S02-068 | Separate original dual write, seven relay claims, integrated proof and replay risk. |
| S03 | 4 | RAW-S03-060, RAW-S03-081, RAW-S03-112, RAW-S03-041 | Probe future Payment scope, insufficient bulkhead evidence, ten test dimensions and provider deferral. |
| S04 | 4 | RAW-S04-001, RAW-S04-012, RAW-S04-016, RAW-S04-054 | Preserve Inventory strengths alongside marker risk, outbox choice and DLT proof. |
| S05 | 4 | RAW-S05-003, RAW-S05-014, RAW-S05-021, RAW-S05-060 | Distinguish frontend scope, durability, provisioning and profile loading. |
| S06 | 4 | RAW-S06-002, RAW-S06-003, RAW-S06-038, RAW-S06-122 | Compare mixed infrastructure summaries, repeated fallback risk and deferred platform options. |
| S07 | 4 | RAW-S07-011, RAW-S07-012, RAW-S07-014, RAW-S07-020 | Separate version repair from remaining declarations, EventType uncertainty and sequencing. |
| S08 | 4 | RAW-S08-016, RAW-S08-021, RAW-S08-027, RAW-S08-034 | Compare profile and IP assumptions, security deferral and gateway versus discovery ownership. |
| S09 | 4 | RAW-S09-008, RAW-S09-012, RAW-S09-034, RAW-S09-039 | Test generic headings, parent convention and multi-part discovery policy. |
| S10 | 4 | RAW-S10-003, RAW-S10-004, RAW-S10-044, RAW-S10-106 | Compare observability summaries, repeated resilience configuration gap and exporter deferral. |
| S11 | 4 | RAW-S11-001, RAW-S11-011, RAW-S11-015, RAW-S11-018 | Contrast positive build boundary, Notification naming, shared serialization ownership and upgrades. |
| S12 | 5 | RAW-S12-001, RAW-S12-233, RAW-S12-234, RAW-S12-381, RAW-S12-576 | Check roadmap framing, outbox proof versus design, cloud scope and final progress context. |

Primary classifications: HISTORICAL_FINDING 10, DOCUMENTED_DEFERRAL 9,
VERIFICATION_GAP 8, RUNTIME_HYPOTHESIS 7, ARCHITECTURE_DECISION_PROPOSAL 6,
PROPOSED_IMPROVEMENT 5, DOCUMENTED_REMEDIATION 2, SOURCE_OBSERVATION 2,
INSUFFICIENT_EVIDENCE 1.

## AI-0.5.6-B.2-P.2-C1 checkpoint

The supervisor-approved B.2-P.1 illustrative population supplied with the
original B.2-P.2 assignment and repeated in C1 mandates this exact subset
in the frozen table above.

- RAW-S01-001, RAW-S01-025
- RAW-S02-012, RAW-S02-064, RAW-S02-066
- RAW-S03-060, RAW-S03-081
- RAW-S04-001
- RAW-S12-233

C1 compared exact raw keys against the pinned batches and ordered table.
Nine distinct anchors, each present once in both sets, missing set empty.
Their one-based positions remain 1, 2, 6, 7, 8, 10, 11, 14 and 47.
All 50 selections and their order are unchanged. Completed prefix remains
empty. Next action is [independent C1 regression](REVIEW.md#c1), followed
by supervisor decision. No pilot authority.

## Restart procedure

Before resuming verify the input tree, hashes, schema versions, last accepted
snapshot and review authority. Stop on drift. Append checkpoints here with
assignment, candidate revision or file digests, accepted base, input pin,
contract version, ordered work set, completed prefix and explicit exceptions.
Recompute per-group and cumulative distinct processed, reviewed, accepted
and remaining counts, disposition totals and active/terminal identity counts.
Cite review entries, outstanding decisions and residual or disputed edge
pointers, responsible reviewer and required next evidence. Record exact next
raw ID or pending review action, including interrupted work. Resume incomplete
entries from the last validated boundary. Never infer acceptance from processing.
Keep earlier checkpoints. After pilot acceptance require separate authority
and an ordered remaining set excluding accepted IDs. No target record count.

## P3 input checkpoint

AI-0.5.6-B.2-P.3, 17 December 2026. [C1 regression](REVIEW.md#c1-regression)
and supervisor acceptance establish contract 1.0.0 at the unchanged input pin
above. Author checks reconfirmed the 12 groups, 1,669 register links,
classification and compound totals, 15 artifacts, all nine anchor positions
and exact table order. SHA-256 of the twelve rows joined with LF is
`1550a133f6661a5b995fb40c3a34ca2faf1f34fd780839b9fada1449b0ca48e4`.

Stage 7 clarification precedes draft persistence. [Identity and change](CANONICAL_SCHEMA.md#identity-and-change)
limits ordinals to working notes and excludes JSON targets. Both Edge and
Link require target Id. No permanent allocation is authorised. Supervisor
to clarify how to persist provisional bindings under the closed grammar.
No draft entries, dispositions, relationships, residuals or identities yet.
Every group retains its full input count above. Official completed prefix,
independent pilot review, acceptance and integration remain zero. First
input remains RAW-S01-001. Recheck the pin and reviewed schema before restart.

## P3 continuation authority

P.3 stopped at CLARIFICATION_REQUIRED with zero drafts. On 17 December 2026
the supervisor approved [B2-P3-CL-001](REVIEW.md#b2-p3-cl-001--provisional-persistence-representation)
for AI-0.5.6-B.2-P.3-C. Resume at RAW-S01-001 through the frozen table only.
Use [working notes](pilot/README.md) for bindings. Independent verification
remains pending. No change to the accepted input or contract 1.0.0.

## P3C-DRAFT-1

AI-0.5.6-B.2-P.3-C, 17 December 2026. Same PR #16 input, raw and canonical
1.0.0, empty accepted base and frozen table above. [Candidate hashes and
checks](REVIEW.md#p3c-draft-1). Draft prefix 50/50 from RAW-S01-001 through
RAW-S12-576, no skipped entries. The table counts distinct occurrences.
Every group has zero independently reviewed or accepted occurrences.
Official remaining equals input, including the draft. Outside means outside
this pilot, with no authority to proceed.

| Source | Input | Draft | Cumulative | Mapped | Unresolved | No standalone | Substantive | Context | Outside |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 01 | 88 | 5 | 5 | 5 | 0 | 0 | 14 | 2 | 83 |
| 02 | 115 | 4 | 9 | 4 | 0 | 0 | 22 | 0 | 111 |
| 03 | 132 | 4 | 13 | 3 | 1 | 0 | 13 | 0 | 128 |
| 04 | 115 | 4 | 17 | 4 | 0 | 0 | 15 | 0 | 111 |
| 05 | 137 | 4 | 21 | 4 | 0 | 0 | 5 | 0 | 133 |
| 06 | 154 | 4 | 25 | 4 | 0 | 0 | 28 | 0 | 150 |
| 07 | 24 | 4 | 29 | 4 | 0 | 0 | 6 | 0 | 20 |
| 08 | 87 | 4 | 33 | 4 | 0 | 0 | 8 | 0 | 83 |
| 09 | 109 | 4 | 37 | 4 | 0 | 0 | 16 | 0 | 105 |
| 10 | 114 | 4 | 41 | 4 | 0 | 0 | 10 | 0 | 110 |
| 11 | 18 | 4 | 45 | 4 | 0 | 0 | 5 | 0 | 14 |
| 12 | 576 | 5 | 50 | 3 | 0 | 2 | 4 | 1 | 571 |
| Total | 1669 | 50 | 50 | 47 | 1 | 2 | 146 | 3 | 1619 |

Zero PARTIALLY_MAPPED and CONTEXT_ONLY. RAW-S12-001 and RAW-S12-576
supply general aims and procedure. RAW-S03-081 retains the only residual
at /entryFragments/10/residual/0. Review its effective-mode evidence request.
No disputed edges reported yet. ME-01 through ME-05 remain open.

Draft ACTIVE 124, terminal 0, accounts 143. All UNDECIDED with both checks
NOT_ASSESSED. Accepted identities, reservations, allocations and accepted
prefix remain zero. Next action is independent review of this exact candidate
from the first binding, including B1-F02, B1-F03 and B2-P3-CL-001.
No next processing input authorised. Recheck pin, table, hashes and all
bindings before review. Stop on drift.

## P3C-DRAFT-2

AI-0.5.6-B.2-P.3-C1, 17 December 2026. Same PR #16 input, contracts 1.0.0,
empty accepted base and frozen order. [Hashes and checks](REVIEW.md#p3c-draft-2).
P.3-R required corrections to draft 1. The corrected draft covers all 50
through RAW-S12-576 without exceptions. The preceding per-group table,
cumulative totals and outside counts apply unchanged. Independent regression
and acceptance of draft 2 are zero in every group. Official remaining
1,669, accepted 0. No processing of the other 1,619 authorised.

47 MAPPED, one UNRESOLVED and two NO_STANDALONE_CONCERN. The sole residual
at /entryFragments/10/residual/0 still requires Payment bulkhead configuration,
proxy and execution evidence. No other incomplete coverage. 114 provisional
ACTIVE, zero terminal, 143 accounts, 149 edges and 21 links. All UNDECIDED,
both checks NOT_ASSESSED. No reservations or authoritative data.

Next action is independent regression from RAW-S01-001 of the entire
corrected candidate, including the [nine corrections](pilot/README.md#p3c-draft-1-to-p3c-draft-2),
B1-F02, B1-F03 and the residual. Recheck pin, hashes, order and all bindings.
Stop on drift. Supervisor acceptance and allocation remain outstanding.

## P4 accepted pilot

17 December 2026, AI-0.5.6-B.2-P.4-I. [Independent regression](REVIEW.md#p4-pilot-regression)
and [supervisor acceptance](../SUPERVISOR_REVIEW.md#p4-pilot-acceptance)
advance the provisional checkpoint only. Same PR #16 pin, raw and canonical
1.0.0. The [frozen table](#frozen-pilot-input) remains unchanged at
`1550a133f6661a5b995fb40c3a34ca2faf1f34fd780839b9fada1449b0ca48e4`.
The entire ordered prefix through RAW-S12-576 is independently reviewed
and accepted provisionally. In the [per-group table](#p3c-draft-1) use
Draft and Cumulative for both provisional measures. Dispositions, edge
counts and Outside stand unchanged. Every group's authoritative processed,
reviewed and accepted counts remain zero. Official accepted consolidation
**0/1,669**, all 1,669 outstanding. No authority over the other 1,619.

| Measure | Accepted provisional population |
|---|---|
| Identities | 114 ACTIVE, zero terminal, 143 historical accounts |
| Kinds | 26 VERIFICATION_GAP, 27 DEFICIENCY, 19 IMPROVEMENT, 17 DECISION_QUESTION, 15 SAFEGUARD, 10 RISK_HYPOTHESIS |
| States | All UNDECIDED, implementation and runtime both NOT_ASSESSED, all 17 questions PENDING |
| Coverage | 50 entries, 47 MAPPED, 1 UNRESOLVED, 2 NO_STANDALONE_CONCERN, 0 PARTIALLY_MAPPED, 0 CONTEXT_ONLY |
| Evidence | 149 edges, 146 substantive and 3 contextual |
| Roles | 130 SUPPORTS, 13 DOCUMENTS_DEFERRAL, 3 DOCUMENTS_REMEDIATION, 3 CONTEXT |
| Dependence and strength | 121 ORIGINAL, 28 DERIVED, 134 DIRECT, 15 INDIRECT |
| Selectors | 150 including residual, 42 WHOLE, 63 PART, 45 TEXT |
| Links | 21 total, 12 OVERLAPS, 1 DEPENDS_ON, 7 QUALIFIES, 1 SUPERSEDES with 4 explicit account pairs |

All 129 parts survive across 25 occurrences. PART or WHOLE reaches 113
distinct parts. Check the other 16 through TEXT and entry explanations,
including headings and exclusions. These are zero-based parts of RAW-S01-001
(0), RAW-S02-066 (0), RAW-S06-002 (1, 7, 8), RAW-S08-016 (0, 1, 3),
RAW-S08-021 (0, 1), RAW-S08-027 (0, 1, 4), RAW-S09-008 (0, 1) and
RAW-S10-044 (0). B1-F02 and B1-F03 remain full-population obligations.
ME-01 through ME-05 remain OPEN.

Keep RAW-S03-081 UNRESOLVED with its single WHOLE remainder at
`/entryFragments/10/residual/0`. Effective Payment defaults, configuration,
proxy path and execution trace remain needed. Preserve RAW-S12-001 and
RAW-S12-576 as NO_STANDALONE_CONCERN without targets. No other residual
or disputed edge reported. No engineering or deployment conclusion follows.

## Controlled materialisation

**Proposal only.** Next action is separate supervisor authorisation for
allocation and materialisation of this exact pilot. The current canonical
inventory comprises README.md, CANONICAL_SCHEMA.md, REVIEW.md, this manifest
and the two pilot files only. No permanent identities, reservations (including
withdrawals), allocation history, records, mappings or amendments exist.
Syntax examples and local ordinals consume no numbers.

1. Recheck governance, both checkouts, accepted input pin, schema, historical
   integrity and the reviewed pilot hashes. Compare evolving documentation
   against its latest authorised checkpoint, retaining the original eleven
   hashes for provenance. Recompute the table digest from the twelve rows
   joined with LF. Rebuild every record binding and every E and L destination
   in child order from [pilot notes](pilot/README.md) and fragments. Require
   exact cardinalities, contiguous ordinals 1 through 114, unique record
   offsets, resolved destinations, the frozen order, nine anchors and all
   totals above. Retain both files byte-identically as historical review
   evidence outside the authoritative series. Their ordinal bindings expire
   as working names and never become live lookup data.
2. With explicit authority, serialize allocation in REVIEW.md. Inspect the
   latest inventory, including terminal records, all previously issued numbers
   and reservations including withdrawals. Stop on any departure from the
   empty baseline. [Identity and change](CANONICAL_SCHEMA.md#identity-and-change)
   requires full match `CAF-(?:[0-9]{4}|[1-9][0-9]{4,})` excluding zero.
   Use the next consecutive numbers above the highest ever issued, starting
   at one on an empty history. Propose **CAF-0001 through CAF-0114** in
   ascending accepted Draft 2 ordinal order. This range is unreserved.
3. In that future operation only, zip the ordered bindings with the authorised
   consecutive sequence. Check 114 unique domain and range members, exact
   set equality, syntax, absence of collisions and both inverse compositions.
   Freeze the correspondence in the dated REVIEW.md reservation entry by
   exact pilot hashes, order rule, endpoints and count, with allocator,
   authority and candidate. Recompute it independently before writing data
   and recheck collisions at acceptance. Never renumber, delete, reactivate
   terminal identities or reuse numbers. Retain withdrawn reservations forever.
4. Copy fragment content into new envelopes. Supply only deferred Record.id,
   Edge.target and Link.target from the bijection. Keep every historical array
   in place and every edge in order. Preserve all qualifications, safeguards,
   proposal and deferral distinctions, shared evidence families, origins,
   issues and gaps. Exclude working wrapper fields and ordinal identifiers.
   Emit deterministic UTF-8 JSON without BOM, LF and final newline. Use two
   spaces for indentation and stable key order for this proposal.

### Proposed initial files

Paths relative to canonical/. Each independent series starts at 001 and
advances consecutively in decimal with at least three digits and no excess
zeros. Keep accepted paths stable. The following split is a planning choice.
Each file contains exactly schemaVersion (string `1.0.0`), review (the new
REVIEW.md key covering every item and edge) and the indicated nonempty array.
Order records numerically and coverage by frozen order within each source.
Each raw ID belongs to one file across snapshots. Initial creation needs no amendment. Do not create a separate allocation
file, duplicate originals or persist an inverse store.

| Path | Payload | Proposed contents |
|---|---|---|
| records/batch-001.json | records | First 38 identities |
| records/batch-002.json | records | Next 38 identities |
| records/batch-003.json | records | Last 38 identities |
| mappings/S01/batch-001.json | coverage | 5 entries |
| mappings/S02/batch-001.json | coverage | 4 entries |
| mappings/S03/batch-001.json | coverage | 4 entries |
| mappings/S04/batch-001.json | coverage | 4 entries |
| mappings/S05/batch-001.json | coverage | 4 entries |
| mappings/S06/batch-001.json | coverage | 4 entries |
| mappings/S07/batch-001.json | coverage | 4 entries |
| mappings/S08/batch-001.json | coverage | 4 entries |
| mappings/S09/batch-001.json | coverage | 4 entries |
| mappings/S10/batch-001.json | coverage | 4 entries |
| mappings/S11/batch-001.json | coverage | 4 entries |
| mappings/S12/batch-001.json | coverage | 5 entries |

### Verification and restart

- Apply the [complete review gates](REVIEW.md#deterministic-candidate-checks)
  to saved files. Reject invalid encoding, duplicate decoded keys, trailing
  data, nulls, nonfinite values, unexpected fields, wrong types, enums,
  missing conditions or duplicate array members. Check kind-specific content,
  support and approval, state and reference conditions, roles, change scope,
  provenance, dependence, issues and gaps. Enforce the entire coverage matrix.
  Resolve all selectors against pinned decoded text with exact scalar offsets,
  quotes and part boundaries. Check group ownership, set equality and every
  represented or excluded clause. The sole remainder moves to S03 coverage
  pointer `/coverage/1/residual/0`.
- From each raw ID follow each complete edge to exactly one record and its
  zero-based historical[accountIndex]. Check integer bounds and exact decoded
  baseline and basis. Only a SUPERSEDES edge requires a distinct prior slot
  in the same target. None occurs here. Reverse by target and slot, separating
  displaced endpoints. Restore source keys and compare complete multisets.
  Require substantive support for every slot and qualifying SUPPORTS for
  each kind, DIRECT for deficiencies and safeguards. Shared roots add no
  independent corroboration.
- Store each link once on its outgoing owner. Compare actual numeric IDs
  for OVERLAPS and CONTRADICTS, keeping the lower owner. Preserve dependent
  to prerequisite, narrowing to limited, later to earlier and predecessor
  to successor directions. Derive and compare inverses. Preserve all four
  pairs from provisional 1 to 3, owner slots 0 and 1 each to target slots
  0 and 1. Verify dates and local Order intent only, excluding other
  publishers, relay delivery and automatic dispatch. Reject dangling,
  self or duplicate links and cycles in dependency, successor, identity
  supersession and combined account supersession graphs including prior steps.
- Invert the bijection in memory and compare all decoded content to the
  accepted graph, allowing only envelope, binding and required ownership
  transformations. Reconcile 114 identities, 143 accounts, 149 edges,
  21 links and 50 dispositions with every subtotal above. Recheck historical
  blobs, checksums, register links, both pilot hashes, governance, references,
  indexes, configuration and the authorised diff. Require [fresh independent
  review](REVIEW.md#future-authoritative-review) and supervisor acceptance.
- Stop on drift, collision, inaccessible proof, interrupted writes or any
  failed check. Withhold acceptance and further allocation. Record the failed
  step, file hashes, reservation status and last validated prefix. Isolate
  incomplete outputs from use. Reconcile against the last accepted snapshot
  and reservation ledger under supervisor direction before resuming. Never
  infer a release from failure. Rebuild from verified inputs under confirmed
  authority and rerun all checks and review.
- After acceptance amend affected files in place with an immutable
  `amendments/change-NNN.json` in acceptance order, using the same envelope
  with singular amendment Change. Pin priorCommit, operation, exact file
  deltas including induced mappings (before Git-content SHA-256 or ABSENT
  for creation, after SHA-256), reason, evidence, author and date. Reject
  stale bases. Append new accounts without moving or repurposing slots.
  For CORRECT preserve prior meaning and support, name the index, reason
  and remaining validity, and reconcile all references together. Retrieve
  history at priorCommit. A fundamentally different assertion needs retirement
  and fresh allocation. Amendments never override the snapshot.

## P4 materialised pilot

2026-12-17, AI-0.5.6-B.2-P.4. [P4-CANDIDATE-1 inventory and hashes](REVIEW.md#p4-candidate-1)
and [permanent reservation](REVIEW.md#p4-reservation) supersede the proposal
and empty inventory above. Same PR #16 pin and both contracts 1.0.0.
Initial candidate against an empty authoritative base. Three 38-record
batches cover CAF-0001 through CAF-0038, CAF-0039 through CAF-0076 and
CAF-0077 through CAF-0114. Twelve mapping batches follow the frozen order,
including S03. Zero amendments. Only envelopes, record IDs and child
targets were supplied. Pilot files remain unchanged historical evidence.

Author validation reproduced every subtotal in [P4 accepted pilot](#p4-accepted-pilot)
for the saved candidate. All 114 active, zero terminal. Processed prefix
50/50 through RAW-S12-576 (17 E, 20 O, 13 D), no skips. In the
[per-group table](#p3c-draft-1), Draft and Cumulative now also give materialised
counts. Input, disposition, edge and Outside columns were rechecked unchanged.
For each group independently reviewed and accepted authoritative counts
are zero. Official remaining equals Input. Total accepted **0/1,669**.
No coverage for the other 1,619. No disputed edge reported.

RAW-S03-081 remains UNRESOLVED at mappings/S03/batch-001.json
`/coverage/1/residual/0`. Recover historical Payment configuration, defaults,
proxy path and execution trace before reconsideration under separate authority.
RAW-S12-001 and RAW-S12-576 remain targetless. B1-F02 and B1-F03 survive
within the pilot, including 15 safeguards and 129 parts with the same 16
indirectly accounted positions listed above. Full-population obligations
continue. ME-01 through ME-05 remain OPEN.

Next action is independent authoritative review of all 15 files by a
reviewer yet to be assigned. Recheck the reservation, hashes, source meaning,
chronology, qualifications and residual under the [review gates](REVIEW.md#future-authoritative-review).
Retain the Draft 1 comparison limitation. No next raw ID authorised.
Separate supervisor acceptance and integration remain outstanding.

## P4 authoritative acceptance

2026-12-17, AI-0.5.6-B.2-P.4-F. Same PR #16 input revision and raw and
canonical 1.0.0. [Authoritative review and acceptance](REVIEW.md#p4-candidate-1-authoritative-acceptance)
supersede the earlier pending materialisation checkpoint. The accepted
authoritative prefix is the complete frozen 50 through RAW-S12-576, no
skips or extra occurrences. For each source in the [per-group table](#p3c-draft-1),
Draft and Cumulative now give processed, independently reviewed and locally
accepted authoritative counts. Outside gives remaining counts. The frozen
row SHA-256 remains 1550a133f6661a5b995fb40c3a34ca2faf1f34fd780839b9fada1449b0ca48e4.

| Measure | Current accepted authoritative accounting |
|---|---:|
| Issued permanent identifiers | 114 |
| Reserved identifier population | 114 |
| Withdrawn identifiers | 0 |
| Locally accepted authoritative identities | 114 |
| Locally accepted historical coverage | 50 |
| Integrated authoritative identities | 0 |
| Integrated authoritative historical coverage | 0 |
| Remaining historical occurrences outside accepted pilot coverage | 1619 |
| Authoritative amendments | 0 |

Locally accepted authoritative coverage advances from 0/1669 to 50/1669.
All 50 dispositions count, including the unresolved and targetless entries.
B.2 remains IN_PROGRESS and repository integration NOT_STARTED.
B.1 remains COMPLETE_AND_INTEGRATED.

| Measure | Preserved accepted population |
|---|---|
| Record kinds | 26 VERIFICATION_GAP, 27 DEFICIENCY, 19 IMPROVEMENT, 17 DECISION_QUESTION, 15 SAFEGUARD, 10 RISK_HYPOTHESIS |
| State | 114 ACTIVE, 114 UNDECIDED, implementation and runtime NOT_ASSESSED, 17 decision questions PENDING |
| Coverage | 47 MAPPED, 1 UNRESOLVED, 2 NO_STANDALONE_CONCERN, 0 PARTIALLY_MAPPED, 0 CONTEXT_ONLY |
| Accounts | 143 |
| Evidence | 149 edges, 130 SUPPORTS, 13 DOCUMENTS_DEFERRAL, 3 DOCUMENTS_REMEDIATION, 3 CONTEXT |
| Links | 21, 12 OVERLAPS, 1 DEPENDS_ON, 7 QUALIFIES, 1 SUPERSEDES, 4 explicit account pairs |
| Selectors | 150 including residual, 42 WHOLE, 63 PART, 45 TEXT |
| Historical locators and compound parts | 135 pinned locators, 129 represented parts |

RAW-S03-081 remains UNRESOLVED at mappings/S03/batch-001.json
`/coverage/1/residual/0` with the existing evidence request.
RAW-S12-001 and RAW-S12-576 remain targetless. B1-F02 and B1-F03 are
preserved within this pilot only. Their full-population obligations and
ME-01 through ME-05 remain open. The Draft 1 comparison limitation,
shared evidence dependence, provisional identity review basis and
unassessed application/runtime are retained in the
[supervisor acceptance](../SUPERVISOR_REVIEW.md#p4-authoritative-acceptance).

Restart at controlled staging of the finalised combined 26-path candidate,
subject to separate authority. Recheck the finalisation report fingerprints,
review references, reservation, historical pin and complete accepted graph.
No next raw ID authorised. Owner publication approval, mandatory remote CI
and controlled integration remain separate. After pilot integration, a
reusable validator and accelerated consolidation workflow may be proposed
under new authority.

## S11-CANDIDATE-1 continuation

2026-12-22. AI-0.5.6-B.2 S11 wrapper consolidation Step 8-C, author Codex.
PR #17 integrated the authoritative pilot at
1711a4688efd61bcd576ebe6bd13d5615cc0b1e8. PR #18 integrated the toolkit at
f39c9e9a56eaf8c6f9a772cb3252f2ab9958ea6d, the current base.
These supersede the historical pre-integration checkpoints. Accepted and
integrated population remains 114 identities and 50 coverage entries.
Historical input pin and contract 1.0.0 stand. Step 7-D02 authorises
the local candidate following S11-D01 semantic design acceptance and
owner-reported Step 8-A/B PASS. See [reservation and author checks](REVIEW.md#s11-candidate-1).

| Population | Accepted/integrated | Local candidate |
|---|---:|---:|
| Issued and reserved | 114 | 116 |
| Withdrawn | 0 | 0 |
| Canonical identities (all active) | 114 | 116 |
| Historical coverage | 50 | 52 |
| Outside coverage | 1619 | 1617 |
| S11 outside coverage | 14 | 12 |
| MAPPED | 47 | 49 |
| UNRESOLVED | 1 | 1 |
| NO_STANDALONE_CONCERN | 2 | 2 |
| PARTIALLY_MAPPED / CONTEXT_ONLY | 0 / 0 | 0 / 0 |
| Historical accounts | 143 | 147 |
| Mapping edges | 149 | 153 |
| Canonical relationships | 21 | 21 |
| Explicit supersession pairs | 4 | 4 |
| Evidence supersession edges | 0 | 0 |
| Record / mapping batches | 3 / 12 | 4 / 13 |
| Amendments | 0 | 0 |
| Authoritative JSON / all canonical JSON | 15 / 16 | 17 / 18 |

Only RAW-S11-012 and RAW-S11-013 are processed in this candidate, with
CAF-0115 and CAF-0116 respectively. The 1,669 historical occurrences
across 12 groups and 12 raw batches are preserved. All 116 candidate
identities remain ACTIVE, UNDECIDED, implementation and runtime
NOT_ASSESSED. The 17 decision questions remain PENDING. No new links,
residuals or engineering dispositions.

RAW-S03-081 remains UNRESOLVED, RAW-S12-001 and RAW-S12-576 targetless.
B1-F02 and B1-F03 full-population obligations, ME-01 through ME-05 and
the Draft 1 comparison limitation remain open/applicable as recorded above.
B.1 COMPLETE_AND_INTEGRATED; B.2 IN_PROGRESS. Next boundary is independent
candidate review, including the S11-IR-005 transition inventory, then
separate supervisor verdict and owner acceptance. Hosted verification,
publication and integration remain outstanding.

## S11-CANDIDATE-1 accepted local checkpoint

2026-12-22, AI-0.5.6-B.2 Step 12-A. Following independent Step 11
technical and semantic verification and the separately executed owner
Step 11-R1 regression, supervisor S11-D04 accepted regression recovery,
S11-D05 accepted the original candidate with documented non-blocking
limitations, and owner Step 12-D01 APPROVED the reviewed original
eight-file candidate and bounded documentation finalisation.
See [acceptance ledger](REVIEW.md#s11-candidate-1-acceptance-finalisation).
This advances the acceptance state of the preceding continuation.
The 116 permanent reservations (zero withdrawals) and the two new
authoritative data files remain unchanged.

| Population | Integrated base | Accepted local |
|---|---:|---:|
| Historical occurrences | 1669 | 1669 |
| Canonical identities | 114 | 116 |
| Active identities | 114 | 116 |
| Deficiencies | 27 | 29 |
| Historical accounts | 143 | 147 |
| Evidence mapping edges | 149 | 153 |
| Substantive edges | 146 | 150 |
| Coverage entries | 50 | 52 |
| MAPPED | 47 | 49 |
| Outside coverage | 1619 | 1617 |
| S11 remaining | 14 | 12 |
| Canonical relationships | 21 | 21 |
| Explicit supersession pairs | 4 | 4 |
| Amendment files | 0 | 0 |
| Authoritative JSON files | 15 | 17 |
| All canonical JSON files | 16 | 18 |

All additional dimensions in [candidate accounting](#s11-candidate-1-continuation)
and the reviewed [author verification](REVIEW.md#candidate-author-verification)
remain applicable. Both new records remain ACTIVE, UNDECIDED, implementation
and runtime NOT_ASSESSED. No operational resolution is established for either
wrapper concern. RAW-S03-081 remains UNRESOLVED, the two targetless entries
remain, and the Draft 1 comparison limitation, B1-F02/B1-F03 and ME-01
through ME-05 remain applicable.

B.1 COMPLETE_AND_INTEGRATED, toolkit foundation integrated (PR #18),
wider B.2 IN_PROGRESS. S11 local candidate ACCEPTED with documented
Windows symbolic-link limitation. Independent finalisation verification
PENDING, owner staging and commit PENDING, publication PENDING, mandatory
remote CI PENDING (including hosted zero-skip verification), integration
PENDING. Integrated master remains at f39c9e9a56eaf8c6f9a772cb3252f2ab9958ea6d.
