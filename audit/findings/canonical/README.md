# Architectural consolidation

AI-0.5.6-B.2-P.2 establishes the [1.0.0 contract](CANONICAL_SCHEMA.md)
after supervisor acceptance of P.1. The [accepted contract](../SUPERVISOR_REVIEW.md#b2-contract-acceptance)
governs the P.3 draft. Start at the [manifest](CONSOLIDATION_MANIFEST.md)
for the historical pin and frozen pilot. Apply [review gates](REVIEW.md)
before advancing. The [B.1 register](../README.md) remains historical evidence.

## Future authoritative storage

Paths below are relative to this directory. Create files only for actual data.
Use UTF-8 JSON, LF and a final newline. Number files from 001 in decimal,
padding to at least three digits without excess zeros. Each series advances
independently, including each source group. Keep accepted paths stable.

- records/batch-NNN.json owns identities, assessments and canonical links.
- mappings/Sxx/batch-NNN.json owns coverage for raw IDs from that exact
  S01 through S12 group. A raw ID belongs to one file across all snapshots
  of the accepted series. Amend it there.
- amendments/change-NNN.json records a reviewed transition between snapshots.

At a given snapshot scan mapping batches by rawId, resolve selectors against
the original occurrence and follow target and accountIndex to the exact historical
account. For SUPERSEDES also resolve prior in that record. Reverse by target and index,
distinguishing selected and displaced endpoints. Retain the entire edge,
rawId and review. Traverse explicit link pairs in either direction.
Follow report references and source locators through the raw batch.
For retired identities include historical support and follow outgoing successors.
Find predecessors by scanning incoming links. Derive component, issue and gap
views from these files and inherited source context. Do not persist inverse
lists, duplicate originals, separate lookup stores or competing mappings.

## Historical issue boundaries

Use [inventory S17-S21](../SOURCE_INVENTORY.md) and the A.2 reconciliation.
Preserve #8 publication epic, #9 dispatch implementation, #10 integrated proof
and #11 Inventory investigation as distinct scopes. For #10 retain the recorded
dependency on #9 with a DEPENDENCY reference to #9 explaining direction.
#12 is GOVERNANCE only, never technical corroboration. Keep ME-04 visible.
No inference about live status, ownership changes, migration or resolution.

## Provisional pilot

[Working notes](pilot/README.md) implement B2-P3-CL-001. Only the Markdown
binds local ordinals. The accompanying JSON contains incomplete fragments.
Neither file enters the authoritative series. For review status and restart
see [review](REVIEW.md#p3c-draft-1) and [manifest](CONSOLIDATION_MANIFEST.md#p3c-draft-1).
