# Architectural evidence contract 1.0.0

Markdown carries context and decisions. UTF-8 JSON batches carry one source group and one bounded extraction each. The example defines required keys and nesting. All keys are required except relatedRawIds, compoundParts, gapReferences and originalFields, which become mandatory when that information exists.

## Batch

* schemaVersion is the exact version string. batchId is a unique immutable string. assignmentId identifies the originating work. sourceGroupId is an inventory ID S01–S12.
* originalReportReference names the original artifact. originalReportSha256 is its 64-digit hexadecimal byte hash. Require both for historical import. For new work without a separate report use null for both and explain in limitations. reviewReference is a review locator string or null pending review.
* extractionCommit identifies the checkout read during extraction. persistenceBaseCommit identifies the checkout before writing. continuationCommit identifies the verified restart revision when known. Use full 40-digit hexadecimal Git IDs or null with a limitation. Record the eventual persistence commit in a later checkpoint. Never predict it.
* coverage describes section boundaries. recordCount is a positive integer equal to the length of occurrences, an array of objects. limitations lists batch qualifications.

## Occurrence fields

Strings are nonblank. Lists are arrays of nonblank strings unless otherwise specified. An empty list means no entries recorded. Explain unavailable evidence in limitations. Null means unknown or unavailable only where allowed. Never infer absent facts. Resolve shared report headings, legends, baseline defaults and row overrides losslessly. Preserve combined prose intact when separation would require inference.

| No. | Key and type | Meaning |
|---|---|---|
| 1 | rawId string | Immutable RAW-Snn-nnn with inventory group and positive sequence padded to at least three digits. Never recycle or renumber. |
| 2 | originalFindingIds list | Exact source identifiers including aliases, empty for unnumbered rows. |
| 3 | sourceReferences[].sourceId string | First reference matches batch group. Additional references identify supporting sources. |
| 4 | sourceReferences[].path string | Exact repository-relative path with forward slashes at extraction. |
| 5 | sourceReferences[].heading string or null | Original section or heading. |
| 6 | sourceReferences[].lines integer pair or null | Inclusive one-based start and end. Repeat references for disjoint ranges. |
| 7 | title string | Original title or faithful description. |
| 8 | affectedComponents list | List each documented component once, including components named in applicable source headings. Keep the documented terminology and any broader scope. Compare exact entries without aliasing or case folding. |
| 9 | observation string or null | Documented problem or observation. |
| 10 | consequence string or null | Documented risk, consequence or benefit. |
| 11 | evidenceReferences list | Supporting locators such as paths with lines, report sections, tests or issue comments. |
| 12 | primaryClassification string | Exactly one approved value except for B1-F05 below. |
| 13 | documentedStatus string or null | Source-baseline status including qualifications. |
| 14 | potentialSupersession list | Later records that might qualify the statement. |
| 15 | overlapAndIssues list | Possible overlaps and existing issue mappings with qualifications. |
| 16 | limitations list | Row-specific evidence limits and missing context. |

sourceReferences is a nonempty object array. Each reference includes historicalBaseline (date, revision or checkpoint string, nullable) for the underlying claim. originalText stores the verbatim extraction statement. originalClassification stores the verbatim primary label or code. Both are strings. Preserve additional columns, raw locators and inherited context in originalFields, a JSON object keyed by original field names. relatedRawIds, compoundParts and gapReferences are lists of recorded links, constituent descriptions and gap IDs respectively.

## Component retrieval

In this unpublished 1.0.0 candidate, affectedComponents supports component filtering. Keep each materially relevant identity as a standalone entry when an applicable heading, explicit component description, substantive register statement or supplementary relationship establishes it. Keep broader scope and meaningful descriptions in their original order. Append missing identities in source-backed terminology. For example, retain "Kafka configuration ownership" and append "Kafka" when the heading establishes Kafka as the subject. Distinguish Kafka, Spring Kafka and Kafka Exporter. Use exact entries without substring inference, aliases, case folding or service-name mapping.

Event classes, topics, listener inputs, domain identifiers, incidental mentions, test infrastructure, proposed alternatives, later supersession and implementation APIs alone do not establish affected components. Explicit proposed responsibilities may be indexed while retaining their proposed status. Coverage is selective. Consult original statements and evidence references for dependencies or relationships a filter may miss.

## Approved primary vocabulary

```text
SOURCE_OBSERVATION
HISTORICAL_FINDING
RUNTIME_HYPOTHESIS
VERIFICATION_GAP
DOCUMENTED_REMEDIATION
PROPOSED_IMPROVEMENT
DOCUMENTED_DEFERRAL
ARCHITECTURE_DECISION_PROPOSAL
INSUFFICIENT_EVIDENCE
```

Only historical S02 may carry null primaryClassification while B1-F05 is outstanding. Preserve the evidence code verbatim in originalClassification and the complete combined cell in originalFields. Record B1-F05 in limitations. Require reviewed semantic normalisation before B.2 and retain the original alongside any amendment. No automatic translation.

## Counting and identity

countingCategory is one string per occurrence. Apply in order.

1. E means explicitly identified occurrences, including named findings and identified milestones regardless of classification. Issue mentions alone do not qualify.
2. D means unnumbered remediation or decision records, covering documented remediation, deferral or architecture decision proposals.
3. O means all remaining unnumbered observations, including positive observations and improvement proposals.

Preserve S02’s first code independently from its second evidence code. Its historical D bucket includes operational procedures. Reconcile differences against the general rule under B1-F05 without recasting 48 E, 23 O and 44 D. S03 counts Problems A–F as identifiers and treats Phase 1 priority numbers as sequence labels. Read each table header because column positions vary.

One compound row counts once. Preserve independently recorded repeats. Future canonical mappings link raw IDs and canonical IDs many-to-many with rationale. Neither splitting nor merging changes historical counts.

### Pre-integration clarifications (P2A-RF-002 and P2A-RF-003)

Version 1.0.0 remains the initial unpublished candidate. Format each positive integer sequence in decimal with only enough leading zeroes to reach width three. RAW-S01-001 is valid, RAW-S01-0001 is noncanonical and 1000 expands naturally. Reject duplicate identifiers and duplicate numeric sequences within a source group.

In originalFields retain each original column name and its unmodified cell content, including dashes, combined codes, qualifiers and aliases. Keep the complete table row and header with delimiters, one-based report line and inherited context under a separate _context key. Reference shared legends and longer notes by report location. Keep the full combined statement in observation and originalText when a separate consequence cannot be isolated. Preserve mixed status, evidence and relationship cells intact. A locator for potential supersession points to material for review and asserts no replacement.

Synthetic fragments below illustrate preservation only. Exclude them from all counts. The S02 example retains its historical code and pending B1-F05 condition.

```json
{
  "countingCategory": "D",
  "originalClassification": "O",
  "primaryClassification": null,
  "limitations": ["B1-F05 OPEN. Example only."],
  "originalFields": {
    "C / Evidence": "D / O",
    "Procedure note": "Illustrative procedure, scope unknown",
    "_context": {"heading": "Example procedure", "baseline": "Example checkpoint"}
  }
}
```

One synthetic compound occurrence inherits a heading and checkpoint across disjoint source ranges and retains an extra source column.

```json
{
  "compoundParts": ["Example claim", "Example callback"],
  "sourceReferences": [
    {"sourceId":"S01","path":"example.md","heading":"Example flow","lines":[1,2],"historicalBaseline":"Example checkpoint"},
    {"sourceId":"S01","path":"example.md","heading":"Example flow","lines":[7,8],"historicalBaseline":"Example checkpoint"}
  ],
  "originalFields": {"Original note":"Claim and callback together", "Additional qualifier":"Unverified"}
}
```

## Illustrative batch

Synthetic example only. The sample ID, path context, hashes and line numbers make no historical assertion. Exclude this block from all registers.

```json
{
  "schemaVersion": "1.0.0",
  "batchId": "example-only",
  "assignmentId": "illustration",
  "sourceGroupId": "S07",
  "originalReportReference": "example.txt",
  "originalReportSha256": "0000000000000000000000000000000000000000000000000000000000000000",
  "extractionCommit": "1111111111111111111111111111111111111111",
  "persistenceBaseCommit": "2222222222222222222222222222222222222222",
  "continuationCommit": null,
  "reviewReference": null,
  "coverage": "Example section",
  "limitations": ["Illustration only. Review and restart revision unavailable."],
  "recordCount": 1,
  "occurrences": [{
    "rawId": "RAW-S07-999",
    "originalFindingIds": [],
    "sourceReferences": [{
      "sourceId": "S07",
      "path": "audit/shared-events.md",
      "heading": "Example section",
      "lines": [1, 2],
      "historicalBaseline": "Illustrative snapshot"
    }],
    "title": "Example contract",
    "affectedComponents": ["Shared Events"],
    "originalText": "The example lists one contract.",
    "observation": "The example lists one contract.",
    "consequence": null,
    "evidenceReferences": ["example.txt, example section"],
    "originalClassification": "SOURCE_OBSERVATION",
    "primaryClassification": "SOURCE_OBSERVATION",
    "documentedStatus": "Observed in example",
    "potentialSupersession": [],
    "overlapAndIssues": [],
    "limitations": ["No consequence documented."],
    "countingCategory": "O"
  }]
}
```

## Deterministic checks and amendments

Reject invalid JSON, duplicate keys, unsupported versions, unrecognised fields outside originalFields, missing fields, incorrect types, invalid nulls or classifications. Check positive ordered ranges against the cited revision, inventory paths, group prefixes, batch and raw ID uniqueness across batches, coverage gaps, references and artifact hashes. Reconcile category sums, row counts and exact ID sets against the report and manifest. Flag unresolved references and discrepancies for review. Structural success alone cannot establish semantic fidelity.

Keep accepted originals immutable. Append a reviewed amendment keyed by batch and raw ID with prior and proposed values, reason, evidence, date and reviewer disposition. Version contract changes explicitly. Update checkpoint totals only after reconciliation and preserve previous accounting.
