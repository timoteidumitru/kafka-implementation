# Findings validation toolkit

AI-0.5.6-B.2-T.7-I extends the accepted AI-0.5.6-B.2-T.2 foundation with
read-only canonical record and mapping structural validation.
It uses the Python standard library
and targets Python 3.11 and later. Execution was verified on Windows with
Python 3.13.5. Other interpreter versions and operating systems have yet
to be tested.

## Usage

From the repository root:

    python -B tools/findings/validate.py
    python -B tools/findings/validate.py --format json
    python -B -m unittest discover -s tools/findings/tests -v

The default repository is resolved relative to the script. From another
directory, use the script's absolute path. To inspect an isolated dataset:

    python -B tools/findings/validate.py --repo-root "path/to/fixture" --format json

The fixture root must contain audit/findings/raw and audit/findings/canonical,
with at least one recognised raw batch. Canonical payload directories are
optional because the contract permits a snapshot before materialisation.
No manifest parsing or exact expected-file inventory check is performed.
The historical repository regression separately checks the accepted
population. The CLI reads bytes and does not write repository data or caches.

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
  Pilot JSON contributes only to file accounting.

The implementation uses two passes over identity and mapping populations
so reference resolution is independent of traversal order. The tests use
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
| Selectors | WHOLE, PART and TEXT closed shapes, zero-based index/start, positive end, start < end, nonblank quote and plain pointer with valid tilde escapes. Applies to edges and remainders. | `test_selector_shapes`, `test_remainder_selector`, `test_selector_resolution_deferred` |

Review.md requires separate evidence and review for historical,
implementation, runtime, disposition and approval assertions. Field
presence and vocabulary checks establish structural properties only.
Requirements involving material unknowns, mechanism quality, responsibility,
applicable governance, issue #10 dependency direction, inherited gap
associations, required account support, actual displacement or provenance
require external evidence or interpretation. The condition requiring
SUPERSEDES account pairs when displacement applies to specific accounts
also requires interpretation. Pending approval may carry a decisionRef
because the contract permits references to related proposals.

The unchanged JSON loader decodes the integer token -0 as Python 0.
The digits-only lexical rule cannot be recovered from decoded objects;
this specific check is deferred. All decoded integer values must be
nonnegative (positive where specified), with booleans and Decimal values
excluded. Unicode scalar validity is also enforced by the loader.

## Exit codes and output

| Code | Status | Meaning |
| --- | --- | --- |
| 0 | PASS | All enabled checks passed |
| 1 | FAIL | Invalid dataset content or unsupported JSON artifact |
| 2 | ERROR | Invalid invocation, missing required input, filesystem access failure or unsupported symbolic link in the scanned tree |

Operational failure takes precedence if input cannot be read. Missing
raw/canonical directories or the absence of recognised raw batches are
operational failures. The CLI checks the discovered population; exact
inventory agreement remains a later check. An empty canonical population
is allowed when historical inputs are available.

The human report lists populations, checks and diagnostics. Diagnostic
paths, JSON Pointers and messages use JSON-style ASCII escaping without
outer quotes, keeping control characters and non-ASCII text visible on
ASCII-compatible output encodings. JSON mode preserves the original
diagnostic values and
emits one object with status, implemented_checks, deferred_checks,
semantic_assessment, population and diagnostics. Invocation errors with
an explicit JSON format also emit JSON. The explicit --help option
displays command help. Diagnostics are sorted by relative path, JSON
Pointer, diagnostic code and message. An empty pointer denotes the
document root; parser errors additionally provide line and column when
available. No timestamps or absolute checkout paths are included.

## Deferred validation

NOT_IMPLEMENTED includes historical Git pins and exact snapshot/hash
verification, inventory agreement, comprehensive nested historical raw
validation, source range reconciliation, selector resolution (including
array token interpretation, string bounds and quote equality), external
account and prior index resolution, exact account baseline/basis matching,
link target resolution, relationship graph traversal and cycle detection,
identity reservation history, historical lifecycle transitions, complete
amendment verification, review locators, evidence support and provenance
interpretation, conditional evidence applicability, issue and gap
association interpretation and the lexical negative-zero limitation above.
Formatting conventions such as indentation and stable property order
and pilot fragment schemas remain outside this slice.

PASS means the enabled checks succeeded. Full contract compliance,
semantic fidelity, architectural equivalence, causal support, review
acceptance, implementation and runtime behaviour require further
verification and independent assessment.
