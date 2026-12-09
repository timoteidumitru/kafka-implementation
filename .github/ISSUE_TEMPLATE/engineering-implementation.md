---
name: Engineering Implementation
about: Define a scoped defect, feature, technical debt, or engineering task with testable outcomes.
---

## Engineering objective

<!-- What problem or capability is this assignment about? State the intended business or engineering outcome. -->

## Background and evidence

<!-- Link relevant architecture findings, audit IDs, issues, reproduction evidence, source paths and the baseline commit. Separate direct observations from assumptions. -->

## Current and expected behaviour

<!-- Describe current behaviour or the existing limitation, then state the intended behaviour. -->

## Impact and failure scenarios

<!-- Identify affected operations and applicable reliability, consistency, concurrency, security, performance or operational risks. Label potential impact separately from observed production impact. -->

## Proposed classification and dependencies

<!-- Reference applicable native milestones, labels, parent issues and sub-issues. List blockers, related issues and decisions requiring approval. Propose classification only where useful. Accepted fields in Order Platform — Engineering Backlog are authoritative. Use Work Type (Defect, Feature, Technical Debt or Engineering Task), Service and Complexity where relevant. Priority is engineering urgency, Severity is potential impact and may be unset, and Complexity is relative implementation effort independent of delivery dates. -->

## Implementation scope

<!-- List affected components, shared contracts, in-scope changes and exclusions. Obtain separate workspace and execution authorisation under AGENTS.md. -->

## Engineering constraints and design considerations

<!-- Identify compatibility, transaction and service boundaries, event contracts, concurrency guarantees, recovery, security and operational constraints. Record alternatives and unresolved decisions where relevant. Leave the design open where investigation is still needed. -->

## Acceptance criteria

<!-- List observable outcomes with conditions and expected results an independent reviewer can assess. -->

## Verification strategy

<!-- Plan applicable unit, integration, contract, concurrency, regression and failure-scenario checks. Capture intended Red, Green and Refactor evidence where TDD applies. Use real dependencies where database, transaction or messaging guarantees depend on them. Record executed checks in Completion evidence. -->

## Operational and compatibility considerations

<!-- Describe migration, deployment, rollback, observability and compatibility needs. Obtain explicit approval for significant architecture changes and destructive operations. -->

## Completion evidence

<!-- Record the candidate commit, PR reference (use “Related to #123”), executed commands and results, evidence gaps, unresolved risks, independent technical review, required CI and applicable post-merge verification. A PR or merge alone is insufficient evidence of completion. -->

<!--
Use AGENTS.md for governing agent instructions. Issue creation and template selection confer no priority, readiness or execution authority. Initialise authorised Project additions as Backlog. Move to Ready once evidence, scope, dependencies and acceptance criteria are sufficient. Keep implementation, Verification, independent Review and Integration distinct. Enter Integration after independent technical review is accepted; authorised PR publication, mandatory CI and owner approval may still be outstanding. Merging requires applicable mandatory remote CI, including Maven verify where required, satisfaction of branch governance requirements and explicit repository-owner acceptance. Done requires applicable post-merge verification and repository owner acceptance. Obtain authorisation before creating, closing, reopening, reprioritising or otherwise changing issues or Project items.
Remove unused placeholders or mark sections N/A with a brief reason. Never publish credentials, access tokens, personal information, unredacted sensitive logs, confidential environment details or exploit-enabling evidence. Escalate sensitive findings to the repository owner through an approved private channel before public disclosure.
-->
