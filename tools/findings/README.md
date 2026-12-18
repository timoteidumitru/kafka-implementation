# Findings validation toolkit

AI-0.5.6-B.2-T.2 implements the first bounded, read-only increment of
architectural knowledge validation. It uses the Python standard library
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

NOT_IMPLEMENTED includes historical Git pins and byte hashes, inventory
agreement, all nested closed-object schemas and conditional requirements,
raw historical category and source range reconciliation, canonical
relationship graphs and identity reservations, account indices and prior
pointers, selector resolution, support and provenance, review locators,
issue and gap references, amendment semantics and history. Formatting
conventions such as indentation and stable property order are also
outside this slice. Pilot fragment schemas are outside the authoritative
validation scope. The validator makes no claim of full contract
compliance. Semantic fidelity, architectural equivalence, causal support,
review acceptance, implementation and runtime behaviour require
independent evidence and assessment.
