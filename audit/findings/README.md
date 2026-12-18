# Architectural evidence

Use [Progress](PROGRESS.md) and the [Extraction manifest](EXTRACTION_MANIFEST.md) for the current authoritative population and acceptance state. Read [Supervisor review](SUPERVISOR_REVIEW.md) and [Evidence gaps](EVIDENCE_GAPS.md) before interpreting counts. Use the [Source inventory](SOURCE_INVENTORY.md) to locate an audit, the [Extraction manifest](EXTRACTION_MANIFEST.md) to locate its register and the [Schema](FINDINGS_SCHEMA.md) to interpret the JSON batches.

## Integrated historical evidence

The previously integrated [PR #13 checkpoint](SUPERVISOR_REVIEW.md#continuation-04-integration-confirmation) preserved eight original [artifacts](evidence/) and five [batches](raw/). Start from a raw ID, open its group’s batch and use originalFields._context.reportLine to find the exact row in originalReportReference. Source reference lines point into the audit itself. Consult the report legends and relationship sections before interpreting combined fields. PR #15 integrated all 12 historical batches. The integrated S02 batch retained 115 conditional nulls. The integrated [amendment register](SUPERVISOR_REVIEW.md#s02-classification-amendments) explains each accepted label. Original codes and extraction-time limitations remain unchanged. [B1-F05 closure](SUPERVISOR_REVIEW.md#s02-acceptance) took effect through [PR #16](SUPERVISOR_REVIEW.md#pr-16-integration). See the [canonical contract](canonical/README.md) for the separate B.2 layer.

For RAW-S03-112, each proposed dimension in compoundParts has a matching evidenceReferences entry with four pipe-separated fields (description, audit locator, report locator and comma-separated raw IDs). relatedRawIds records their union. The proposal establishes neither test execution nor missing coverage.

Use the [component retrieval rules](FINDINGS_SCHEMA.md#component-retrieval) when filtering. The [current review](SUPERVISOR_REVIEW.md#component-review) links the approved scope to exact before and after arrays. PR #13 completed [P2B-SF-001 byte-preservation verification](EXTRACTION_MANIFEST.md#p2b-sf-001-byte-checks).

## Which evidence answers the question?

[AGENTS.md](../../AGENTS.md) governs work here. This index preserves what the existing audits and extraction reports said at their own baselines. Leave those sources intact.

* For checked-in behaviour, follow production code, queries, migrations and applicable configuration at the cited revision. Deployment claims require runtime evidence. A test supports only its exercised assertions.
* For intended design, use approved decisions. Record conflicts with implementation and distinguish proposals, historical findings and hypotheses.
* For extraction history, prefer the original report and its inherited context. A summary can record a disposition without proving every underlying claim.
* GitHub Issues track engineering work and Projects track planning. Candidate links imply neither current status nor permission to migrate the backlog.

## Incremental persistence

1. At each completed source or coherent section of a large source, prepare a candidate checkpoint. Consider an intermediate checkpoint after roughly 50–100 new occurrences as a project convention. Record coverage and the next boundary.
2. Under separate authority, preserve repository-suitable originals separately from JSON. Retain stable raw IDs, positive observations, repeats and compound boundaries. Future B.2 canonical findings may combine or split these through links.
3. Update the manifest, review record and progress together. Reconcile counts and independently verify fidelity against originals. Record corrections as reviewed amendments preserving prior values and rationale.
4. Use explicitly authorised commits and pushes for durable checkpoints. Track candidate, independently verified, accepted and integrated states separately. Record actual review and owner-controlled integration references only when available.
