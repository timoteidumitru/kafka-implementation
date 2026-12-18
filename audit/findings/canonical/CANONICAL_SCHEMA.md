# Canonical evidence contract 1.0.0

Independent of the immutable [raw contract](../FINDINGS_SCHEMA.md).
One record represents one independently assessable assertion or question.
Compare kind, responsibility, scope, mechanism and effect. Combine repeats
only if one assessment preserves every qualification. Separate independently
changing controls, failures, proof obligations and choices. Shared vocabulary,
technology or issue alone cannot establish identity.

## JSON grammar

Closed objects, required fields unless marked ?, no nulls. T means nonblank
Unicode scalar string, Z nonnegative decimal JSON integer (digits only),
N positive Z, [X] nonempty array of distinct X. Uppercase alternatives are
exact strings. Ref is T resolving to an immutable revision, path and section
or line range, or a stable review or decision artifact with exact locator.
SHA means 64 lowercase hex digits of SHA-256 over Git content without header.

Each file has schemaVersion (literal "1.0.0"), review (T identifying its
REVIEW.md entry at that snapshot) and exactly one payload field matching
[location](README.md): records [Record], coverage [Entry] or amendment Change.
Review covers every item and edge in the file. Identify any exceptions by
file and JSON Pointer. The least advanced applicable review governs acceptance.

## Record

- id Id, kind per table, assertion T, components [Component], concern Concern,
  scope T (boundary, responsibilities and exclusions), significance T
  (architectural property or decision affected and why).
- mechanism? T, consequence? T, uncertainty? T per table. Include other
  applicable details when known and always state material unknowns in
  uncertainty, including conflicts or ambiguous ownership.
- historical [Account], implementation Check, runtime Check.
- disposition UNDECIDED | PROPOSED | PLANNED | DEFERRED | DECLINED | COMPLETED,
  dispositionRef? Ref required exactly for non-UNDECIDED states.
- approval? PENDING | APPROVED | REJECTED | WITHDRAWN required only and always
  for DECISION_QUESTION. decisionRef? Ref for related proposals or decisions,
  mandatory authorised decision evidence for non-pending approval.
  governance? [Ref] and issues? [Issue] required for applicable constraints
  and historical associations.
- lifecycle ACTIVE | MERGED | SPLIT | RETIRED, links? [Link] if present.
  Start ACTIVE and UNDECIDED. Engineering completion needs scoped completion
  evidence and changes neither approval nor independent assessments.

For the same option and scope, identify in dispositionRef what work was
proposed, planned or completed. Completing an investigation proves only that
investigation. PENDING, REJECTED, WITHDRAWN and historical deferral grant no
implementation authority. Never present such an option as authorised without
a subsequent applicable authorising decision, reconciliation of prior limits
and evidence for the claimed action. Require APPROVED on the applicable
decision question and cite its decisionRef for authorised implementation.
Approval alone proves neither delivery nor runtime behaviour. Assess each
Check separately even when work is COMPLETED.

| Kind | Required content | Required account basis |
|---|---|---|
| DEFICIENCY | mechanism of historical shortfall against named expectation and consequence identifying exposure | FINDING |
| SAFEGUARD | positive control mechanism and consequence defining protection and limits | OBSERVATION or REMEDIATION |
| RISK_HYPOTHESIS | mechanism with preconditions, conditional consequence and uncertainty with falsifier | HYPOTHESIS |
| VERIFICATION_GAP | uncertainty naming missing proof and verification method, consequence naming blocked conclusion | GAP |
| IMPROVEMENT | proposed mechanism and consequence including benefit and trade-off | PROPOSAL |
| DECISION_QUESTION | choice in assertion, consequence comparing alternatives and uncertainty describing historical decision criteria | PROPOSAL |

Component values are ORDER, PAYMENT, INVENTORY, NOTIFICATION, SHARED_EVENTS,
API_GATEWAY, EUREKA, KAFKA, MYSQL, INFRASTRUCTURE, OBSERVABILITY, BUILD,
PLATFORM, UNKNOWN. List multiple responsible components for shared boundaries.
Reserve PLATFORM for platform-wide scope and UNKNOWN alone for unresolved
ownership. Resolve aliases against [retrieval rules](../FINDINGS_SCHEMA.md#component-retrieval),
inventory and audit context. Explain ambiguity on the edge. Headings and
tool mentions alone cannot establish responsibility. Keep original labels
retrievable via the raw reference.

Concern values are STATE, TRANSACTIONS, IDEMPOTENCY, CONCURRENCY, PUBLICATION,
DELIVERY, EVENT_CONTRACT, RECOVERY, DATA, SECURITY, RESILIENCE, CONFIGURATION,
DEPLOYMENT, OBSERVABILITY, BUILD, TESTING, GOVERNANCE, OTHER. Choose the
primary property and explain OTHER in scope. Version vocabulary changes.

Account has baseline T (historical revision or date and section, or explicit
unknown with reason), account T (qualified position), basis OBSERVATION |
FINDING | HYPOTHESIS | GAP | PROPOSAL | REMEDIATION | DEFERRAL | INSUFFICIENT.
Require at least one substantive incoming edge selecting each retained account,
including contrary, qualified and terminal history. Evidence of insufficiency
must ground the stated limitation. Context or a prior pointer alone cannot
supply that support. Preserve opposing accounts.
Explain interpretations differing from the raw label in edge rationale.

Check has state NOT_ASSESSED | SUPPORTED | CONTRADICTED | INCONCLUSIVE,
baseline? T, evidence? [Ref], limits? T. Both checks start explicitly at
NOT_ASSESSED with no other fields. Require all three additional fields for
any assessed state via separately authorised amendment. Implementation needs
independently inspected production paths, applicable queries, migrations and
configuration at a pinned commit. Runtime needs deployed revision, environment,
observation window and execution artifacts. Reject historical-only evidence,
inference from another check or approval, and claims beyond exercised scope.

Issue has number N restricted to 8 through 12, role SCOPE | DEPENDENCY |
GOVERNANCE, source Ref and rationale T. Apply [issue boundaries](README.md).

## Identity and change

Id matches full regex CAF-(?:[0-9]{4}|[1-9][0-9]{4,}) excluding zero.
First possible value CAF-0001 is syntax guidance only. Draft ordinals are
local working notes expiring with the draft, never JSON targets. After
independent identity review and explicit allocation authority, serialize
reservations in REVIEW.md against the latest inventory and all reservations.
Record next consecutive numbers above the highest ever issued, date, allocator,
authority and candidate. Recheck collisions at acceptance. Retain withdrawn
reservations forever. Allocation grants no acceptance. Only independently
reviewed and supervisor-accepted snapshots enter the authoritative population.

Link has type below, target Id, scope T, rationale T, evidence [Ref].
The containing record alone stores the outgoing link. Derive inverses.

- DEPENDS_ON goes from dependent to prerequisite.
- QUALIFIES goes from narrowing assertion to limited assertion.
- SUPERSEDES goes from demonstrably later to earlier assertion. Cite both
  dates and identify displaced and remaining scope. Its endpoints are whole
  identities (owner to target within that scope). Only this link type permits
  accounts? [Pair]. Require it exactly when the displacement also applies to
  specific account pairs. Pair has later Z in owner.historical and earlier Z
  in target.historical. Enumerate every evidenced pair and justify each in
  rationale with citations. No implicit pairing.
- CONTRADICTS and OVERLAPS are symmetric, owned by lower numeric ID only.
- MERGED_INTO and SPLIT_INTO go from predecessor to successor.

Reject self-links, duplicate (owner,type,target,scope), dependency cycles,
supersession cycles and cycles in combined successor descent. Merge two or
more predecessors by marking each MERGED with one MERGED_INTO to a common
fresh identity. Mark a split predecessor SPLIT with two or more SPLIT_INTO
to fresh identities explaining scope partition. No other successor links.
RETIRED means withdrawal without successor. Keep terminal identities readable
with last support, history and successor paths. Never delete, reuse, reactivate
or renumber. Preserve old edges and review each successor's mappings in the
same change. Filter lifecycle for active views. Supersession alone never
retires an identity or closes engineering work.

After acceptance require Change for every edit to accepted data. Change has
operation CORRECT | REASSESS | MERGE | SPLIT | RETIRE, priorCommit T (full
40 lowercase hex Git revision), files [Delta], reason T, evidence [Ref],
author T, date T (valid YYYY-MM-DD). Delta has path T (unique affected record
or mapping file), before SHA or literal "ABSENT" for creation, after SHA.
Retrieve prior and replacement values from priorCommit and reviewed snapshot
pinned by review. Verify exact changed data files including induced mappings.
Keep amendment files immutable in acceptance order. Reject stale bases.
Correct in place only if identity survives. Retire and allocate anew for a
fundamentally changed assertion. Amendments never override JSON snapshots.

Within an accepted identity freeze each historical position to its original
assertion. Append new accounts. Never compact, reorder, recycle or repurpose
slots. Use reviewed CORRECT for correction, qualification or account retirement.
Record the affected index, prior meaning, reason and remaining validity in
Change.reason and make qualifications or retirement explicit in account text.
Retain the supported historical position even when withdrawn. For a different
proposition append a separate account if identity survives. Review and reconcile
all affected edges, prior pointers, pairs and links in the same amendment whenever
meaning or validity changes. Preserve prior content and relationship interpretation
by retrieving all files together at priorCommit, never through current indexes.

## Coverage and evidence

Entry has rawId T (exact historical key), disposition below, rationale T for
the whole accounting choice, edges? [Edge], residual? [Remainder], issues?
[Issue] for occurrence-wide associations. Omit absent arrays. Substantive
means any role except CONTEXT.

| Disposition | Substantive edges | Contextual edges | Residual |
|---|---|---|---|
| MAPPED | 1+ | 0+ | absent |
| PARTIALLY_MAPPED | 1+ | 0+ | required |
| CONTEXT_ONLY | 0 | 1+ | absent |
| NO_STANDALONE_CONCERN | 0 | 0 | absent |
| UNRESOLVED | 0 | 0+ | required |

Assign exactly one disposition per processed raw ID regardless of edge count.
First check for residual. With residual choose PARTIALLY_MAPPED if substantive
edges exist, otherwise UNRESOLVED even with valid context. Without residual
choose MAPPED for any substantive edge, then CONTEXT_ONLY for specific
interpretive targets, otherwise NO_STANDALONE_CONCERN. Explain represented,
unresolved and excluded scope as applicable, including why each contextual
target is needed or why none applies. General description or procedure without
a necessary target or unresolved claim qualifies for
NO_STANDALONE_CONCERN. Never
invent context or discard substantive evidence merely because it supports an
existing assertion. MAPPED means complete representation of meaningful historical
assertions and implies no engineering resolution.

Remainder has
selector Selector, reason T, next T (needed evidence or decision), gaps? [Gap].
Gap is ME-01 through ME-05. Carry applicable inherited codes on affected edges
or remainders. Explain exclusions in entry rationale. A technical uncertainty
can be fully represented. Reserve residual for incomplete mapping and never
use UNRESOLVED for unprocessed work.

Edge has selector Selector, target Id, role below, rationale T explaining
inference, scope T including qualifications, accountIndex Z, baseline T,
basis per Account, provenance [Ref] pinpointing underlying sources,
strength DIRECT | INDIRECT | INSUFFICIENT, dependence ORIGINAL | DERIVED |
UNKNOWN, origins? [Ref], gaps? [Gap], issues? [Issue], scopeOfChange? T.
Include applicable gaps and issue associations at narrowest relevant scope.
Reject duplicate (rawId,selector,target,accountIndex,role,prior if present,scope).
At the snapshot under review resolve target to exactly one Record and
accountIndex to exactly historical[accountIndex] there, with
0 <= accountIndex < historical.length. Reject missing, ambiguous, mistyped
or out-of-range references. Require exact decoded baseline and basis equality
with that account only. Neither field identifies an account, even together.
Direction is always selected raw evidence to the selected account.

- SUPPORTS grounds an account, including the existence of a proposal or gap.
- CONTRADICTS supplies an incompatible position at comparable scope.
- DOCUMENTS_REMEDIATION records a correction and remaining limits.
- DOCUMENTS_DEFERRAL records postponement and its conditions.
- SUPERSEDES records later evidence displacing an earlier account.
- CONTEXT provides interpretation alone.

Require scopeOfChange exactly for remediation, deferral and supersession.
Give displaced and unaffected scope and prior baseline there. For SUPERSEDES
also require prior? Z (forbidden otherwise) resolving under the same bounds
in the same target and snapshot. accountIndex selects the later account,
prior the distinct earlier one. Cite both positions and prove chronology.

For each snapshot reject cycles (including self-loops) in both directed graphs:

1. Identity graph with every SUPERSEDES Link from owner to target.
2. Account graph with vertices (Id, index), every SUPERSEDES evidence step
   from (target, accountIndex) to (target, prior), and every explicit Link
   pair from (owner, later) to (target, earlier). Check their union so paths
   can alternate levels wherever the exact account endpoints coincide.

Identity-only links have no account transition. Require independent review of
pair completeness, actual displacement, compatible scope and historical dates.
Acyclicity proves no chronology. Never infer equivalence, succession or
dependency from shared components, baselines or concerns.
Preserve contradictions and uncertain chronology without forcing replacement.
No role implies operational closure.

DIRECT explicitly states the historical proposition. INDIRECT needs a stated
inference. INSUFFICIENT cannot establish it. Require a non-INSUFFICIENT
SUPPORTS edge matching a required basis for every identity including terminal
ones. Require DIRECT for deficiency and safeguard. Evidence can directly
establish a reported uncertainty without proving the underlying behaviour.

ORIGINAL requires primary artifacts in provenance. Require origins exactly
for DERIVED, tracing upstream references to primary artifacts. Reject circular
chains. For UNKNOWN explain missing provenance. Group shared roots as one
family and treat unknown or partially shared origins conservatively.
Independent corroboration requires reviewed disjoint technical observations
with distinct acquisition paths explained in rationale. Repeated reports,
IDs or selectors alone never raise confidence.

## Selectors

Resolve within the unique decoded occurrence at the pinned input. Selector
has exactly one of these shapes:

- type WHOLE alone selects the entire occurrence.
- type PART with index Z selects compoundParts[index], including singleton
  arrays. Require an existing nonblank string.
- type TEXT with pointer T, start Z, end N, quote T selects a string slice.
  Use a nonempty RFC 6901 plain JSON Pointer relative to the occurrence,
  beginning with slash. Decode ~1 as slash then ~0 as tilde. Reject other
  escapes, URI fragments, missing keys, append tokens and non-string leaves.
  Array tokens match 0 or [1-9][0-9]* in full. Use exact object keys.

Indices are zero-based. Count Unicode scalar values after decoding, including
line breaks exactly as stored. Require start < end <= string length and exact
quote equality on [start,end). No trimming, normalisation or fuzzy relocation.
Repeated text requires the explicit interval and rationale distinguishing
its context. Use separate edges for disjoint spans. Prefer WHOLE for uniform
scope, PART for complete parts, TEXT for narrower claims. Use content fields,
never identifiers as proof. Inspect report row, inherited headings, legends,
limitations, adjacent qualifications and audit references even for fragments.
Explain overlaps and account for each compound part and contrary clause.
If meaning remains ambiguous use a valid enclosing selector for residual
review. Invalid selectors fail.
