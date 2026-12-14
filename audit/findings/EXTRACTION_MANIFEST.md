# Extraction manifest

Historical B.1 reports record master at 95cc44656bd96d896f29429e7eeb39b20527d63c. The same commit starts P.2A and P.2B. Underlying audit dates vary by section. PR #13 integrated 26c0b66d1269318a9538ba0f7cce4dd6467ae4bb at 211dcf935534b82f27f4fda8f047df0cf82df0b4, the S04 extraction, persistence and continuation baseline.

## Register accounting

P.2B-F records 377 accepted historical occurrences, 377 externally available, 377 imported and 377 independently accepted by P.2B-C2-R. Historical accounting remains 107 E / 197 O / 73 D with 262 approved labels and 115 S02 exceptions. Original evidence artifacts preserved locally total 8/8. Architectural source groups completed total 5/12 with seven outstanding. Canonical findings remain at zero.

P.2A counted first-column register IDs in the external continuations, excluding prose, references and subtotals. Each interval is inclusive, unique and continuous. E/O/D are reported accounting categories defined in [the schema](FINDINGS_SCHEMA.md). Counts include positive and compound evidence and cannot measure unresolved defects.

| Source | Continuation | Raw interval | E/O/D | Accepted | External rows | JSON imported | P.2B-R semantically clear before correction |
|---|---|---|---|---:|---:|---:|---:|
| S01 | 01 | RAW-S01-001–RAW-S01-088 | 52/29/7 | 88 | 88 | 88 | 86 |
| S07 | 01 | RAW-S07-001–RAW-S07-024 | 0/18/6 | 24 | 24 | 24 | 23 |
| S11 | 01 | RAW-S11-001–RAW-S11-018 | 1/16/1 | 18 | 18 | 18 | 18 |
| S02 | 02 | RAW-S02-001–RAW-S02-115 | 48/23/44 | 115 | 115 | 115 | 115 |
| S03 | 03 | RAW-S03-001–RAW-S03-132 | 6/111/15 | 132 | 132 | 132 | 131 |
| Total | | | 107/197/73 | 377 | 377 | 377 | 373 |

At P.2B-F, S04, S05, S06, S08, S09, S10 and S12 had no accepted ranges or batches. See checkpoint rows for candidate import. P.2B-R inspected every row. P.2B-C-R verified the four P.2B-C corrections. See [current batches](#current-batches) for P.2B-C2-I. Continuation 01 reconciles to 130 (B1-F01). The 262 non-S02 rows carry approved labels. S02 retains all 115 original coded entries pending B1-F05. Category totals preserve historical conventions.

## Preserved artifacts

All eight files below are byte-matched candidate copies in [evidence/](evidence/). SHA256SUMS.txt covers only the six original reports. SUPERVISOR-HANDOVER.md is a prepared summary. Hashes refer to working files.

Six original reports matched SHA256SUMS.txt byte fingerprints. Continuation numbers identify the corresponding B1 files.

| External report | SHA-256 |
|---|---|
| [A1-source-discovery.txt](evidence/A1-source-discovery.txt) | BBD8ADDBFE81C04BFAFB3D04789ED1C3257892FC06787EE3BE3D1D82B6DE2A08 |
| [A2-evidence-reconciliation.txt](evidence/A2-evidence-reconciliation.txt) | D35E7DE9A2274B7A0E7757D81257769E874846B366FD1E580361E37EE4B519A0 |
| [B1-continuation-01.txt](evidence/B1-continuation-01.txt) | 4803478AA70773DDC2A94B5BD9B51D45B3A87D8240B7E652336C1DF7A2681B95 |
| [B1-continuation-02.txt](evidence/B1-continuation-02.txt) | B3A8ADB078169DA200A8B699BCE94636CAD31CB680CEC10D5FAE2285A453372D |
| [B1-continuation-03.txt](evidence/B1-continuation-03.txt) | A0CA02588F4967EE702562D02A1223DF678202C0417973FA82CF55F73EB913AE |
| [P1-persistence-design.txt](evidence/P1-persistence-design.txt) | FCA4001D4411593C61A016041E892E63735CE124F1F5BA00CCC69448B203C8BC |

Separately fingerprinted inputs outside the six-report list follow.

| External supporting file | SHA-256 |
|---|---|
| [SHA256SUMS.txt](evidence/SHA256SUMS.txt) | 5F505F19251DAFAC10FB3F7AA2BC532FAAC3A8932AA3A2D935D78465221A257C |
| [SUPERVISOR-HANDOVER.md](evidence/SUPERVISOR-HANDOVER.md) | 9D02F215D8E99DC55BE98C80B7C1F92CF44A96A46EA54C9D5B76B3538914E823 |

## Current batches

P.2B-C2-I (2026-12-12) preserves all 377 register representations and changes only affectedComponents. Compare the [reversible amendments](SUPERVISOR_REVIEW.md#reversible-amendments) with the historical P.2B-C hashes below. The supervisor accepted P.2B-C2-R at P.2B-F.

| Batch | Changed | Unchanged | SHA-256 |
|---|---:|---:|---|
| S01-batch-001 | 5 | 83 | DEC9C59C5C68F8AD70BBB2DE7B2AA319BFC6BBBED90B3818E5E47C299786DCBB |
| S02-batch-001 | 16 | 99 | F8EC36E334253FFCBFEBF31CB825EE767FE94F2E9B2B0427E9EBAED3C8115D61 |
| S03-batch-001 | 44 | 88 | AFC4FC586075301D5D65F411D64F9E2591C180802F2B4DD15F54DCB38DA5F690 |
| S07-batch-001 | 0 | 24 | BED8545C16E111FC3BB9ABEFE227FA3810589AED5CAD0F023D30478AB5525C86 |
| S11-batch-001 | 0 | 18 | 1F91B7363C6DC072721D1F32A194033FD6B7FC28CFC367A2CB6E6B6D4DEB84EE |

## P.2B-C batch checkpoints

| Batch | Report lines (inclusive) | Rows | Candidate SHA-256 |
|---|---|---:|---|
| [S01](raw/S01/batch-001.json) | 48–135 | 88 | 3FF84860082019A4B61AA4CC259D621CB4538B9315413E2674A4752FD428148C |
| [S07](raw/S07/batch-001.json) | 143–166 | 24 | BED8545C16E111FC3BB9ABEFE227FA3810589AED5CAD0F023D30478AB5525C86 |
| [S11](raw/S11/batch-001.json) | 174–191 | 18 | 1F91B7363C6DC072721D1F32A194033FD6B7FC28CFC367A2CB6E6B6D4DEB84EE |
| [S02](raw/S02/batch-001.json) | 302–638 | 115 | 66328ADD34ED6FB0AF02CA56DFB485957DE1E8EA8AFFE7502EE57E10BAF7410B |
| [S03](raw/S03/batch-001.json) | 312–781 | 132 | 57F5AEB79D65561ADF70FE4555D5B11C4F479CD620609EC4FA776BE0F3908318 |

P.2B-R reviewed the following prior SHA-256 values. S02 and S11 matched their P.2B-C hashes at that review.

* S01 `5F5CE8C3FF37B9002FA1B19F84FEE6843977A10907185A1A74B120038AC746EA`
* S03 `525AC47D726A4DC04C8BBE251D3175A09C6251DDC97C1272D14BE2886C668FEF`
* S07 `82ADC9B0C93877B4E07E66A4DE04FB9FBFE812EA73125AB942A56F6EFD580127`

## P2B-SF-001 byte checks

Original evidence hashes require exact byte equality. Batch hashes identify the reviewed canonical JSON representation (preserved key order, UTF-8 without BOM, literal Unicode, two-space indentation and final LF). When authorised, verify staged and committed JSON against the reviewed batch hashes wherever no transformation is intended. Investigate any unexpected difference.

Windows checkouts may convert line endings in JSON and Markdown outside the protected evidence directory. Check for line-ending conversion separately before concluding that content changed. That allowance never applies to original evidence. [Supervisor confirmation](SUPERVISOR_REVIEW.md#continuation-04-integration-confirmation) closes the PR #13 lifecycle checks.

The root rule `audit/findings/evidence/** -text` applies to all eight artifacts. Git reports text unset and no other effective attributes. Each working copy matches its external original byte for byte. P2B-SF-001 CLOSED for the eight integrated originals.

## Self-verification boundary

P.2B checked each candidate row against the external register, including original cell values, report context, source ranges, classification, identifiers and accounting. Combined observations retain consequences in prose. A null consequence means no separate extraction. The full report remains authoritative for wider relationships and chronology. S02 references on rows 006 and 051 do not turn them into identified findings. S03 Problems A–F retain their identities. P.2B-C compared all five parsed batches with the reviewed input. Only the four records in [the review log](SUPERVISOR_REVIEW.md) changed. All original fields, classifications and counts remain intact.

## Continuation 04 local candidate

Five groups with 377 occurrences are integrated. S04 has 115 extracted, 115 persisted, 115 independently accepted, 115 supervisor-accepted and 0 integrated. The accepted candidate covers six groups and 492 occurrences (107 E / 301 O / 84 D, 377 approved non-null classifications and 115 conditional S02 nulls). Six outstanding groups are S05, S06, S08, S09, S10 and S12. Canonical findings 0.

[Inventory audit](../inventory-service.md) lines 1–576. Working copy 15678 bytes SHA-256 `3DD784C3D6C5AF277F7416FECE4A203D0CEC69C6323BD3538D0A7610E776813D`. Committed LF SHA-256 `65578302234D83B9A7F5032B3E83E8F0B3A0B24938A5192D4A2119E88427B499`. See [section coverage](SOURCE_INVENTORY.md#s04-section-coverage).

* New [register](evidence/B1-continuation-04.txt) lines 86–200, exact SHA-256 `3847719D4218B990346750E6FDD974A13F21D839C9EC3AE1BAE675CB76F05124`. Separate from historical SHA256SUMS.txt.
* [S04-batch-001](raw/S04/batch-001.json) RAW-S04-001–RAW-S04-115, canonical LF SHA-256 `FD8B48C97CC5351749C5D9E0C28DD77E1F1AF3A805AB76DA7BF49EEDC7034F97`. Both new files use UTF-8 without BOM and final LF.

115 rows, E/O/D 0/104/11. SOURCE_OBSERVATION 21, HISTORICAL_FINDING 14, RUNTIME_HYPOTHESIS 4, VERIFICATION_GAP 2, PROPOSED_IMPROVEMENT 63, ARCHITECTURE_DECISION_PROPOSAL 11, DOCUMENTED_REMEDIATION 0, DOCUMENTED_DEFERRAL 0, INSUFFICIENT_EVIDENCE 0.

One row per independent statement, checklist item or test scenario. Combined diagrams retain their parts. [Review and supervisor acceptance](SUPERVISOR_REVIEW.md#s04-review-boundary) followed extraction. The register retains its original execution-stage statements.

## Continuation 05 candidate

audit/notification-service.md at 11269b8bbbbf59f18d7c226690d465df86be5090. Working CRLF 32111 bytes SHA-256 FF6A34EA79007D2B4008EBB61220A09F51D2A2A7FBB5827F58E85C941D37382A. Committed LF 30858 bytes SHA-256 B69997E1859BC22668F5B8AAF5E6DC72E5BA4A4154B1BC96CE6DAA000E1C9294. Only CRLF conversion differs.

PR #13 integrated 377 occurrences in five groups. S04 has 115 accepted and locally committed occurrences. All 137 persisted S05 occurrences have independent and supervisor acceptance, with 0 committed. Together these seven extracted and accepted groups total 629 occurrences (136 E / 373 O / 120 D, 514 approved non-null classifications and 115 conditional S02 nulls). The combined PR will add 252 accepted occurrences. Neither S04 nor S05 has been published or integrated into master. No successful candidate CI result is recorded. Five groups await extraction (S06, S08, S09, S10 and S12). Canonical findings 0.

137 rows, E/O/D 29/72/36. SOURCE_OBSERVATION 22, HISTORICAL_FINDING 27, RUNTIME_HYPOTHESIS 3, VERIFICATION_GAP 5, DOCUMENTED_REMEDIATION 0, PROPOSED_IMPROVEMENT 41, DOCUMENTED_DEFERRAL 13, ARCHITECTURE_DECISION_PROPOSAL 26, INSUFFICIENT_EVIDENCE 0.

* [S05 register](evidence/B1-continuation-05.txt) lines 153-289, exact SHA-256 `57EE734B750B0068C7996FC07A928C5E03363B9DB317CB2B559A8357D263FDDB`.
* [S05-batch-001](raw/S05/batch-001.json) RAW-S05-001 through RAW-S05-137, canonical SHA-256 `BD418F340571F0D468D3630F38551FAFB15DACE1DC2A23549A21EDE94354C0F9`.

Both use UTF-8 without BOM and final LF. The historical checksum list is unchanged. The S04 local commit is the extraction, persistence and continuation baseline. See [owner evidence](SUPERVISOR_REVIEW.md#continuation-05-checkpoint) and [coverage](SOURCE_INVENTORY.md#s05-section-coverage). The 29 E entries comprise N-01 through N-22, CS-01 through CS-06 and the December checkpoint. Repeated actions, scope limits and summary items retain separate rows. [Independent review and supervisor acceptance](SUPERVISOR_REVIEW.md#s05-review-and-acceptance) cover the unchanged register and batch. Their extraction-stage metadata remains historical.
