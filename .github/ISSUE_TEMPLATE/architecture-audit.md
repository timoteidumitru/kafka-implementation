---
name: Architecture Audit & Reconciliation
about: Assess architecture against an accepted baseline and propose evidence-backed backlog changes.
---

## Audit objective and mode

<!-- State the engineering questions and choose incremental, targeted or comprehensive assessment. Any recurring schedule or execution requires separate authorisation. -->

## Baseline and previous accepted checkpoint

<!-- Record the current commit, previous accepted audit checkpoint, changes since that checkpoint, known historical findings and relevant roadmap and backlog areas. -->

## Authorised assessment scope

<!-- List services, architectural concerns and exclusions. Default to read-only. Obtain separate authorisation for tests, infrastructure changes, fixes or backlog changes. -->

## Assessment strategy

<!-- Describe source inspection, architectural reasoning, reconciliation with historical evidence and applicable verification. Cite authoritative industry guidance where used, explain its applicability, and distinguish requirements from context-dependent recommendations. -->

## Architectural findings

<!-- Repeat for each material finding. Use evidence to distinguish confirmed findings from suspected risks. -->

<!--
- Finding ID or existing issue:
- Affected component and architectural concern:
- Observed behaviour and evidence:
- Source paths and relevant commits:
- Root cause or explicitly identified hypothesis:
- Potential impact and failure conditions:
- Proposed Severity (potential impact) and Priority (engineering urgency), where applicable:
- Verification limitations:
- Recommended engineering action:
-->

## Historical finding reconciliation

<!-- Propose a disposition for each reassessed finding: New, Existing and unresolved, Partially addressed, Resolved with evidence, Duplicate, Superseded, Regressed or Inconclusive. Link evidence that addresses the original concern. Implementation files or issue closure alone are insufficient to establish resolution. -->

## Proposed backlog changes

<!-- For each material proposal, link the affected issue or finding and give an evidence-based rationale. Options include creating or updating an issue, adjusting priority or severity, updating dependencies or scope, resolving a finding, reopening or raising a linked regression, consolidating duplicates, or making no change. Reference applicable native milestones, labels, parent issues and sub-issues. Accepted fields in Order Platform — Engineering Backlog are authoritative. Obtain explicit authorisation before any mutation. -->

## Roadmap and architecture implications

<!-- Record proposed changes to sequencing, milestone scope, capability dependencies or architectural decisions. Distinguish recommendations from approved changes. -->

## Evidence gaps and limitations

<!-- Identify unverified runtime behaviour, missing dependencies, inaccessible evidence, unresolved risks and assumptions requiring assessment. -->

## Review and accepted checkpoint

<!-- Link the report, independent review, repository owner decisions and approved next checkpoint. Advance the checkpoint only after review and owner acceptance. -->

<!--
Use AGENTS.md for governing agent instructions. Creating an issue confers no execution authority. Initialise authorised Project additions as Backlog. Ready requires sufficient evidence, defined scope, dependencies and acceptance criteria.
Remove unused placeholders or mark sections N/A with a brief reason. Never publish credentials, access tokens, personal information, unredacted sensitive logs, confidential environment details or exploit-enabling evidence. Escalate sensitive findings to the repository owner through an approved private channel before public disclosure.
-->
