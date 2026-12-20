# Findings validation toolkit

AI-0.5.6-B.2 / T.22 extends the accepted structural, evidence resolution
and historical preservation validator with snapshot relationship integrity.
It uses the Python standard library
and targets Python 3.11 and later. Execution was verified on Windows AMD64 with
Python 3.13.5. Other interpreter versions and operating systems have yet
to be tested.

## Usage

From the repository root:

    python -B tools/findings/validate.py
    python -B tools/findings/validate.py --format json
    python -B tools/findings/validate.py --verify-history
    python -B tools/findings/validate.py --verify-history --format json
    python -B -m unittest discover -s tools/findings/tests -v

The default repository is resolved relative to the script. From another
directory, use the script's absolute path. To inspect an isolated dataset:

    python -B tools/findings/validate.py --repo-root "path/to/fixture" --format json

The fixture root must contain audit/findings/raw and audit/findings/canonical,
with at least one recognised raw batch. Canonical payload directories are
optional because the contract permits a snapshot before materialisation.
Standard validation requires no Git repository or historical objects.
It reports historical preservation as NOT_RUN. The accepted population
is separately checked in the regression suite. The CLI reads bytes and does not write repository data or caches.

## Contract and enabled checks

The authorities are [raw schema](../../audit/findings/FINDINGS_SCHEMA.md),
[source inventory](../../audit/findings/SOURCE_INVENTORY.md),
[extraction manifest](../../audit/findings/EXTRACTION_MANIFEST.md),
[canonical schema](../../audit/findings/canonical/CANONICAL_SCHEMA.md),
[canonical storage rules](../../audit/findings/canonical/README.md),
[review gates](../../audit/findings/canonical/REVIEW.md) and
[consolidation manifest](../../audit/findings/canonical/CONSOLIDATION_MANIFEST.md).

- Scan JSON files recursively under audit/findings. Classify raw batches,
  authoritative records, mappings, amendments and the exact historical
  pilot fragments path. The canonical file numbering rule is positive
  decimal padded to at least three digits without excess zeros.
  The raw batch path convention follows the historical inventory and
  uses the same filename grammar. The raw contract defines the batch ID
  as an immutable string and does not specify a general filename grammar.
  Unexpected JSON paths are reported.
- Read bytes, require strict UTF-8 without BOM, reject duplicate decoded
  properties at any depth, nonfinite constants, invalid JSON, trailing
  data and decoded lone surrogates. Canonical JSON (including pilot)
  requires LF and final newline. Historical raw JSON permits CRLF
  checkout conversion. No encoding repair or normalisation occurs.
- Require version 1.0.0. Check required raw batch envelope keys and
  basic types, canonical review and location-specific payload envelope,
  object entries, identity fields and relevant array types. Canonical
  amendment payloads are checked as objects. Validate raw record counts,
  raw batch IDs, group agreement with directory and first source
  reference, raw and canonical ID syntax and global uniqueness, and
  numeric raw sequence uniqueness within groups. Positive integer
  fields exclude booleans.
- Check unique coverage keys, group agreement and existing raw IDs.
  Check the five coverage disposition strings and each mapping edge's
  canonical target identity. Unresolved dispositions and partial
  population coverage are valid during consolidation.
- Validate closed canonical record and mapping objects, required and
  optional fields, nonblank scalar strings, exact enums and nonempty
  distinct arrays, including nested accounts, checks, issues, links,
  pairs, residuals, edges and selectors. Enforce local conditional
  requirements and bounds described below.
- Derive population counts from recognised paths and decoded arrays.
  Count distinct syntactically valid raw and canonical IDs and unique
  coverage IDs with matching group and existing raw identity. Outside
  coverage is the raw identity set minus that coverage identity set.
  Recorded disposition totals count entries carrying a recognised
  disposition, including duplicates in a failing dataset. File totals
  count discovered recognised paths, even if parsing fails. All
  canonical JSON counts include unexpected JSON below canonical.
  Population values on FAIL are partial observations and can include
  malformed array entries. On ERROR the population is unavailable.
  Pilot JSON contributes only to file accounting. Relationship population
  includes active record entries, historical account slots, evidence mapping
  edges, recognised link types, evidence supersession steps and explicit
  supersession pairs. These are observed populations, including on FAIL.

The implementation collects identities before checking mapping references
and resolves evidence against the collected snapshot after local validation.
Invalid artifact envelopes exclude their contents from evidence resolution and
support. Nested item errors are assessed at their own locations. All members
of a numeric raw sequence collision are ambiguous, including malformed aliases.
Projected duplicate-edge keys preserve decoded types and optional prior presence.
Duplicate identities remain ambiguous. No lookup store is persisted. The tests use
isolated temporary directories and a read-only regression against the
accepted repository. The accepted snapshot counts are test expectations
and are not production validation conditions.

## Structural rule inventory

References below refer to sections of the canonical contract 1.0.0.
The structural tests exercise these rules through the normal validator
entry point. Existing envelope and identity checks continue to operate
alongside the new checks.

| Contract reference | Local structural rule | Regression coverage |
| --- | --- | --- |
| JSON grammar | Closed objects, required fields, no nulls, nonblank scalar strings, nonempty distinct arrays and exact enums. Decoded integers exclude booleans and fractional/exponent forms. | `test_closed_required_and_types`, `test_nested_account_types`, `test_array_cardinality`, `test_edge_integer_bounds` |
| Record, kind table | Require the specified narrative fields for each kind and at least one account with a required basis. Additional historical bases are permitted. | `test_all_record_kind_boundaries` |
| Record, Component and Concern | Exact vocabulary, distinct component list and UNKNOWN alone. | `test_unknown_component_alone`, `test_closed_required_and_types` |
| Record, Account and Check | Closed account and check objects, exact basis and state. Require baseline, evidence and limits for assessed states and prohibit all three for NOT_ASSESSED. | `test_nested_account_types`, `test_assessments_and_disposition`, `test_valid_assessed_decision` |
| Record, disposition and approval | Require dispositionRef exactly for non-UNDECIDED; approval exactly for decision questions; decisionRef for non-pending decision approval. Optional references must be nonblank. | `test_decision_conditions`, `test_assessments_and_disposition` |
| Record, Issue; canonical README, Historical issue boundaries | Integer 8 through 12, exact role, source and rationale; #12 governance only. | `test_issue_boundaries`, `test_issue_twelve_is_governance` |
| Identity and change, Link and Pair | Closed typed links and integer pairs; accounts permitted only for SUPERSEDES; local owner historical index bounds, self-link prohibition, lower numeric symmetric owner, unique projected link key and local lifecycle/successor cardinality. | `test_link_shape_and_lifecycle`, `test_link_local_identity_rules`, `test_split_requires_distinct_successor_targets`, `test_local_pair_bound` |
| Coverage and evidence, Entry and Remainder | Five-disposition matrix using substantive/context edge roles; required or prohibited residual arrays; closed remainder fields and gap vocabulary. | `test_disposition_matrix`, `test_remainder_shape` |
| Coverage and evidence, Edge | Required typed fields, selector, exact role/basis/strength/dependence, nonnegative account indices, provenance, optional issues and gap codes. Unique projected edge key. | `test_edge_required_and_enums`, `test_edge_integer_bounds`, `test_duplicate_edges` |
| Coverage and evidence, role and dependence conditions | scopeOfChange exactly for remediation, deferral and supersession; prior exactly for supersession and distinct from accountIndex; origins exactly for DERIVED. | `test_edge_conditional_fields`, `test_edge_positive_conditions_and_distinct_arrays` |
| Selectors | WHOLE, PART and TEXT closed shapes, zero-based index/start, positive end, start < end, nonblank quote and plain pointer with valid tilde escapes. Applies to edges and remainders. | `test_selector_shapes`, `test_remainder_selector`, `test_selector_resolution_enabled` |

Review.md requires separate evidence and review for historical,
implementation, runtime, disposition and approval assertions. Field
presence and vocabulary checks establish structural properties only.
Requirements involving material unknowns, mechanism quality, responsibility,
applicable governance, issue #10 dependency direction, inherited gap
associations, actual evidence sufficiency, displacement or provenance
require external evidence or interpretation. The condition requiring
SUPERSEDES account pairs when displacement applies to specific accounts
also requires interpretation. Pending approval may carry a decisionRef
because the contract permits references to related proposals.

The strict loader uses an integer-token hook for authoritative record and
mapping batches. It rejects the numeric token -0 with a digits-only
grammar diagnostic before the spelling is lost. JSON strings containing
that text remain valid. Historical raw and provisional pilot decoding
retain their existing integer behaviour. Structural integer checks still
exclude booleans, negative values, decimal and exponent forms. Unicode
scalar validity is also enforced by the loader.

## Cross-artifact rule inventory

| Contract reference | Deterministic rule | Representative regression |
| --- | --- | --- |
| JSON grammar, Z and N | Reject lexical negative zero in authoritative records and mappings at decoding. | test_lexical_negative_zero, test_historical_negative_zero_compatibility |
| Selectors | WHOLE selects a unique raw occurrence; PART selects a zero-based existing nonblank string in compoundParts. | test_parts, test_duplicate_raw_cannot_resolve |
| Selectors | TEXT traverses exact object keys and canonical zero-based array tokens, decoding ~1 then ~0. Requires string content, bounds and exact decoded scalar slice. Explicit raw identity fields cannot serve as selected content. | test_text_pointer_and_scalar_offsets, test_pointer_invalid_traversal |
| Coverage and evidence, Remainder | Apply the same selector rules to residual evidence. | test_residual_resolution |
| Coverage and evidence, Edge | Target resolves uniquely, accountIndex selects the target historical slot, and SUPERSEDES prior selects a distinct slot in the same target. Compare the selected account's exact baseline and basis. | test_account_bounds_and_correspondence, test_prior_bounds, test_duplicate_target_cannot_resolve |
| Identity and change, Pair | Resolve explicit earlier slots against the linked target; the existing local later-slot check remains. | test_external_pair_bounds, test_local_pair_bound |
| Record, Account; Coverage and evidence | Each retained account needs a resolved non-CONTEXT edge. Each identity needs a SUPPORTS edge matching a required basis, with non-INSUFFICIENT strength and DIRECT for DEFICIENCY or SAFEGUARD. Invalid references, duplicate edge keys and duplicate coverage cannot establish support. | test_support_requirements, test_duplicate_edge_cannot_support, test_malformed_entry_does_not_support |

WHOLE does not require compound parts. TEXT offsets count decoded Python
Unicode scalar values, including supplementary-plane characters and stored
line breaks. No text transformations occur. Object keys are exact, so a
numeric-looking object key is distinct from an array index. Raw content
nested under originalFields is extensible; semantic review must assess
whether the selected content actually supports the historical assertion.
Origins are arrays of Ref strings, without Selector objects in contract
1.0.0. Interpreting those upstream locators and acquisition paths remains
deferred.

The support checks apply to every retained account and identity, including
terminal history. Partial population coverage remains valid. Substantive
role and strength checks establish the recorded support relationship.
Semantic assessment remains OUTSIDE_DETERMINISTIC_SCOPE.

## Canonical relationship integrity

All seven canonical link types resolve to exactly one eligible authoritative
record across all batches. Retained terminal records participate in resolution
and traversal. Existing local structure checks enforce self-link, duplicate,
numeric symmetric ownership and outgoing successor cardinality. Incoming
MERGED_INTO edges require at least two distinct eligible predecessor identities
for each resolved target.

Four independent directed graphs are assembled temporarily:

- DEPENDS_ON from dependent to prerequisite.
- SUPERSEDES from later identity to earlier identity.
- MERGED_INTO and SPLIT_INTO together, from predecessor to successor.
- Account supersession from (identity, later slot) to (identity, earlier slot),
  combining qualified SUPERSEDES mapping steps and explicit link account pairs.

QUALIFIES, CONTRADICTS and OVERLAPS impose no general cycle restriction.
Combinations across different graph families may be cyclic without violating
any individual family. Identity-only supersession contributes no account
transition. Account baseline equality and index order imply no transitions.

Structural eligibility is frozen once before evidence and relationship
resolution. An invalid envelope, ambiguous identity or any structural error
within a record excludes that record from graph participation. Subsequent
cross-reference, support and graph diagnostics cannot change that snapshot.
Evidence steps qualify only through the existing evidence resolution and
support eligibility checks, including unique raw and coverage resolution,
selector validity, slot bounds and baseline/basis correspondence. An invalid
external earlier pair slot excludes that pair without excluding its eligible
identity relationship.

Each graph uses iterative three-colour DFS with an explicit stack. Vertices and
outgoing edges (target, path, pointer) are sorted. All components are traversed,
including after a cycle is found. Grey vertices are active on the current path;
black vertices are completed. Report the first deterministic cycle-closing edge
per graph family, with a witness listing the participating vertices in order.
Graph construction and traversal are O(V + E), with sorting O(V log V +
sum(degree(v) log degree(v))) and one O(V) witness construction per family.
Memory is O(V + E), excluding existing snapshot validation and diagnostics.

TARGET_RESOLUTION identifies an unresolved link target, including explicit-pair
links, at its target pointer. MERGE_PREDECESSOR_CARDINALITY identifies the
single eligible incoming merge link at its target pointer. DEPENDENCY_CYCLE,
IDENTITY_SUPERSESSION_CYCLE, SUCCESSOR_CYCLE and ACCOUNT_SUPERSESSION_CYCLE
identify cycle-closing links, mapping edges or explicit account pairs.
Each graph family reports independently.

Relationship regression covers missing and ambiguous identities, invalid
envelopes and owners, retained terminal traversal, numeric ownership,
cardinality, graph composition, converging paths, disconnected components,
invalid account transitions, deterministic ordering and chains exceeding
ordinary recursion depth. Snapshot integrity does not establish chronology,
successor freshness, identity reservation history, historical lifecycle
reconstruction, amendment completeness or semantic relationship correctness.

## Explicit historical preservation

Use `--verify-history` with either reporting format and optionally
`--repo-root` pointing at the actual Git worktree root. Git and the
local objects for the accepted PR #16 merge are required:

- Commit `e3a585c1967e5a41f3faca80c8f178e0b8f8045f`
- Tree `1b99040dba5856340c606da1a81346796da997a6`

The accepted object identities are bound in the validator. It verifies
object types and the commit's tree, then checks the introductory input
pin in both HEAD and the working-copy consolidation manifest. Other
manifest checkpoints may evolve. Expected original audit paths come
from the primary table in the pinned SOURCE_INVENTORY.md. Expected raw
and evidence files come from the pinned tree, including non-JSON files.
The pinned FINDINGS_SCHEMA.md is also governed. These yield 40 inputs
in the accepted dataset (12 sources, 12 raw batches, 15 evidence files
and the raw schema). The counts are regression observations. Expected
inventory is derived from the authority at execution time.

The validator compares committed HEAD bytes exactly to the pinned
content, and separately checks the working-copy inventory and bytes.
Evidence artifacts require exact bytes on both surfaces. Original
source text, historical raw JSON and the raw schema permit either
exact pinned bytes or a complete LF-to-CRLF checkout conversion of
pinned LF text. Mixed line endings, BOM insertion, whitespace edits
and content reserialization can violate preservation. Canonical JSON
continues to require LF. The preserved SHA256SUMS.txt covers the six
original reports named in it. Historical batch report references and
their originalReportSha256 values are independently reconciled with
their evidence bytes. Earlier checkpoint fingerprints, including the
PR #15 S02 batch, retain their historical meaning. The final PR #16
representation is authoritative for this check.

Historical raw and evidence directory inventories are inspected for
unexpected files, including files ignored by Git. Missing inputs,
unsafe links and non-regular historical inputs are diagnosed on the
applicable surface. Canonical growth and unrelated repository files
are outside this preservation inventory. The Git index is not an
independent acceptance surface here. The owner must still verify staged
content and perform separate committed-content acceptance checks.

Git commands run locally with explicit arguments, optional locks and
object replacement disabled, and lazy fetch and network protocols
disabled. Linked worktrees are supported. A shallow or partial checkout
must already contain the required commit, tree and blobs. Missing Git
objects or an inaccessible Git context produce an operational error.
The validator does not fetch missing history or change Git configuration.
Normal Git ownership checks apply.

Filesystem checks reject redirecting path components, including Windows
reparse points, and unsupported path representations before historical
reads. Run against a stable repository snapshot and filesystem. Python
portable path checks and subsequent file reads are separate operations,
so concurrent malicious path replacement is outside the trust model.
Filesystem name equivalence follows the host platform. The trusted
validator code, Git executable, local object storage and environment
must themselves be trustworthy. Byte preservation establishes agreement
with the accepted representation. Historical truth, semantic fidelity,
subsequent amendment legitimacy and repository-wide integrity require
separate review.

## Exit codes and output

| Code | Status | Meaning |
| --- | --- | --- |
| 0 | PASS | All enabled checks passed |
| 1 | FAIL | Deterministic dataset or historical integrity violation |
| 2 | ERROR | Invalid invocation or operational failure preventing required validation |

Operational failure takes precedence if input cannot be read. Missing
raw/canonical directories or the absence of recognised raw batches are
operational failures. Historical mode additionally reports missing governed inputs as inventory
violations. If standard validation also encounters an operational failure
(for example, no recognised raw batch remains), exit 2 takes precedence.
Both sets of available diagnostics are retained. An empty canonical population
is allowed when historical inputs are available.

The human report lists populations, checks and diagnostics. Diagnostic
paths, JSON Pointers and messages use JSON-style ASCII escaping without
outer quotes, keeping control characters and non-ASCII text visible on
ASCII-compatible output encodings. JSON mode preserves the original
diagnostic values and
emits one object with status, implemented_checks, deferred_checks,
semantic_assessment, population, diagnostics and historical_verification.
The latter contains requested, status and the observed pinned population.
NOT_RUN indicates standard validation, VERIFIED indicates completed
historical preservation, FAILED indicates an integrity violation and ERROR
indicates historical verification could not complete. Historical checks
appear in enabled checks only when requested. Invocation errors with
an explicit JSON format also emit JSON. The explicit --help option
displays command help. Diagnostics are sorted by relative path, JSON
Pointer, diagnostic code and message. An empty pointer denotes the
document root; parser errors additionally provide line and column when
available. No timestamps or absolute checkout paths are included.

## Deferred validation

NOT_IMPLEMENTED includes comprehensive nested historical raw validation,
historical source ranges, raw related references and original register
reconciliation,
identity reservation history, historical lifecycle transitions, complete
amendment verification, review locators, semantic evidence sufficiency and
provenance interpretation, conditional evidence applicability, issue and gap
association interpretation.
Formatting conventions such as indentation and stable property order
and pilot fragment schemas remain outside this slice.

PASS means the enabled checks succeeded. Full contract compliance,
semantic fidelity, architectural equivalence, causal support, review
acceptance, implementation and runtime behaviour require further
verification and independent assessment.
