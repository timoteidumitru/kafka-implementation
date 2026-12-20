"""Cross-artifact validation through the normal validator entry point."""
from copy import deepcopy
import unittest

from test_validation import fixture
from validation import validate_artifacts


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        raw, records, mappings = self.data.values()
        self.raw = raw["occurrences"][0]
        self.record = records["records"][0]
        self.entry = mappings["coverage"][0]
        self.edge = self.entry["edges"][0]

    def diagnostics(self):
        return validate_artifacts(self.data)[0]

    def assert_issue(self, code, pointer):
        self.assertIn((code, pointer), [(d["code"], d["pointer"]) for d in self.diagnostics()])

    def test_parts(self):
        self.raw["compoundParts"] = ["one", "two"]
        for index in (0, 1):
            self.edge["selector"] = {"type": "PART", "index": index}
            self.assertEqual(self.diagnostics(), [])
        self.edge["selector"]["index"] = 2
        self.assert_issue("PART_RESOLUTION", "/coverage/0/edges/0/selector/index")
        self.raw["compoundParts"] = {"2": "wrong"}
        self.assert_issue("PART_RESOLUTION", "/coverage/0/edges/0/selector/index")
        self.raw["compoundParts"] = ["", "two"]
        self.edge["selector"]["index"] = 0
        self.assert_issue("PART_RESOLUTION", "/coverage/0/edges/0/selector/index")

    def test_text_pointer_and_scalar_offsets(self):
        self.raw["originalFields"] = {"a/~": ["A\n\U0001f600 Z"]}
        self.edge["selector"] = {"type": "TEXT", "pointer": "/originalFields/a~1~0/0",
                                 "start": 1, "end": 4, "quote": "\n\U0001f600 "}
        self.assertEqual(self.diagnostics(), [])
        self.edge["selector"]["quote"] = "wrong"
        self.assert_issue("QUOTE_MISMATCH", "/coverage/0/edges/0/selector/quote")
        self.edge["selector"]["end"] = 6
        self.assert_issue("TEXT_BOUNDS", "/coverage/0/edges/0/selector/end")

    def test_pointer_invalid_traversal(self):
        self.raw["originalFields"] = {"a": ["text"], "-": "dash", "01": "key"}
        for pointer in ("/originalFields/a/01", "/originalFields/a/-",
                        "/originalFields/a/1", "/originalFields/a/0/x",
                        "/originalFields/a", "/originalFields/missing", "/rawId"):
            with self.subTest(pointer=pointer):
                self.edge["selector"] = {"type": "TEXT", "pointer": pointer,
                                         "start": 0, "end": 1, "quote": "t"}
                self.assert_issue("TEXT_RESOLUTION", "/coverage/0/edges/0/selector/pointer")
        self.edge["selector"].update(pointer="/originalFields/01", quote="k")
        self.assertEqual(self.diagnostics(), [])

    def test_residual_resolution(self):
        self.entry.update(disposition="PARTIALLY_MAPPED", residual=[
            {"selector": {"type": "PART", "index": 0}, "reason": "unknown", "next": "review"}])
        self.assert_issue("PART_RESOLUTION", "/coverage/0/residual/0/selector/index")

    def test_account_bounds_and_correspondence(self):
        self.record["historical"].append({"basis": "DEFERRAL", "baseline": "later",
                                          "account": "deferred"})
        self.entry["edges"].append(dict(self.edge, accountIndex=1, basis="DEFERRAL",
                                        baseline="later", role="DOCUMENTS_DEFERRAL",
                                        scopeOfChange="limited"))
        self.assertEqual(self.diagnostics(), [])
        self.edge.update(accountIndex=2)
        self.assert_issue("ACCOUNT_INDEX", "/coverage/0/edges/0/accountIndex")
        self.edge.update(accountIndex=1)
        self.assert_issue("ACCOUNT_BASELINE", "/coverage/0/edges/0/baseline")
        self.assert_issue("ACCOUNT_BASIS", "/coverage/0/edges/0/basis")

    def test_prior_bounds(self):
        self.record["historical"].append({"basis": "FINDING", "baseline": "later",
                                          "account": "later finding"})
        self.entry["edges"].append(dict(self.edge, accountIndex=1, baseline="later",
                                        role="SUPERSEDES", prior=0, scopeOfChange="scope"))
        self.assertEqual(self.diagnostics(), [])
        self.entry["edges"][1]["prior"] = 2
        self.assert_issue("ACCOUNT_INDEX", "/coverage/0/edges/1/prior")

    def test_support_requirements(self):
        self.edge["strength"] = "INDIRECT"
        self.assert_issue("REQUIRED_SUPPORT", "/records/0/historical")
        self.edge["strength"] = "DIRECT"
        self.edge["role"] = "CONTEXT"
        self.entry["disposition"] = "CONTEXT_ONLY"
        self.assert_issue("ACCOUNT_SUPPORT", "/records/0/historical/0")
        self.edge["role"] = "SUPPORTS"
        self.entry["disposition"] = "MAPPED"
        self.edge["selector"] = {"type": "PART", "index": 0}
        self.assert_issue("ACCOUNT_SUPPORT", "/records/0/historical/0")

    def test_duplicate_edge_cannot_support(self):
        self.entry["edges"].append(dict(self.edge, rationale="duplicate"))
        self.assert_issue("ACCOUNT_SUPPORT", "/records/0/historical/0")

    def test_duplicate_raw_cannot_resolve(self):
        raw = next(iter(self.data.values()))
        raw["occurrences"].append(deepcopy(self.raw))
        raw["recordCount"] = 2
        self.assert_issue("RAW_RESOLUTION", "/coverage/0/rawId")
        self.assert_issue("ACCOUNT_SUPPORT", "/records/0/historical/0")

    def test_duplicate_target_cannot_resolve(self):
        records = list(self.data.values())[1]
        records["records"].append(deepcopy(self.record))
        self.assert_issue("TARGET_RESOLUTION", "/coverage/0/edges/0/target")

    def test_external_pair_bounds(self):
        _, records, _ = self.data.values()
        earlier = deepcopy(self.record)
        earlier["id"] = "CAF-0002"
        records["records"].append(earlier)
        self.entry["edges"].append(dict(self.edge, target=earlier["id"]))
        self.record["links"] = [{"type": "SUPERSEDES", "target": earlier["id"],
                                 "scope": "scope", "rationale": "reason", "evidence": ["ref"],
                                 "accounts": [{"later": 0, "earlier": 0}]}]
        self.assertEqual(self.diagnostics(), [])
        self.record["links"][0]["accounts"][0]["earlier"] = 1
        self.assert_issue("ACCOUNT_INDEX", "/records/0/links/0/accounts/0/earlier")
        self.record["links"][0]["target"] = "CAF-9999"
        self.assert_issue("TARGET_RESOLUTION", "/records/0/links/0/target")

    def test_malformed_entry_does_not_support(self):
        self.entry["unknown"] = "invalid"
        self.assert_issue("ACCOUNT_SUPPORT", "/records/0/historical/0")

    def test_invalid_raw_key_does_not_hide_other_reference_errors(self):
        del self.entry["rawId"]
        self.edge["accountIndex"] = 99
        self.assert_issue("ACCOUNT_INDEX", "/coverage/0/edges/0/accountIndex")

    def test_valid_and_invalid_edges_inspected_independently(self):
        self.entry["edges"].append(dict(self.edge, selector={"type": "PART", "index": 99}))
        diagnostics = self.diagnostics()
        self.assertEqual([d["code"] for d in diagnostics], ["PART_RESOLUTION"])
        self.assertEqual(diagnostics, self.diagnostics())

    def test_duplicate_coverage_cannot_support(self):
        mappings = list(self.data.values())[2]
        mappings["coverage"].append(deepcopy(self.entry))
        self.assert_issue("ACCOUNT_SUPPORT", "/records/0/historical/0")

    def test_terminal_identity_and_insufficient_strength(self):
        self.record["lifecycle"] = "RETIRED"
        self.assertEqual(self.diagnostics(), [])
        self.edge["strength"] = "INSUFFICIENT"
        self.assert_issue("REQUIRED_SUPPORT", "/records/0/historical")

    def test_pointer_exact_boundaries_and_object_keys(self):
        value = ' x\r\n"\\\U0001f600 '
        self.raw["originalFields"] = {"-": value, "~1": ["a"]}
        self.edge["selector"] = {"type": "TEXT", "pointer": "/originalFields/-",
                                 "start": 0, "end": len(value), "quote": value}
        self.assertEqual(self.diagnostics(), [])
        self.edge["selector"].update(start=len(value)-2, quote=value[-2:])
        self.assertEqual(self.diagnostics(), [])
        self.edge["selector"].update(pointer="/originalFields/~01/0", start=0, end=1, quote="a")
        self.assertEqual(self.diagnostics(), [])
        self.edge["selector"]["pointer"] = "/originalFields/~01/" + "9" * 5000
        self.assert_issue("TEXT_RESOLUTION", "/coverage/0/edges/0/selector/pointer")

    def test_malformed_nested_history_and_selector(self):
        self.record["historical"] = [None]
        self.edge["selector"] = {"type": ["TEXT"], "pointer": {}}
        self.assert_issue("TARGET_RESOLUTION", "/coverage/0/edges/0/target")
        self.assert_issue("FIELD_TYPE", "/coverage/0/edges/0/selector/type")

    def test_envelope_versions_exclude_evidence(self):
        for index, expected in ((0, {"RAW_RESOLUTION", "ACCOUNT_SUPPORT", "REQUIRED_SUPPORT"}),
                                (1, {"TARGET_RESOLUTION"}),
                                (2, {"ACCOUNT_SUPPORT", "REQUIRED_SUPPORT"})):
            with self.subTest(index=index):
                data = fixture()
                list(data.values())[index]["schemaVersion"] = "2.0.0"
                codes = {d["code"] for d in validate_artifacts(data)[0]}
                self.assertEqual(codes, expected | {"UNSUPPORTED_VERSION"})

    def test_invalid_envelope_fields_exclude_evidence(self):
        cases = [(0, "recordCount", 2, "RAW_COUNT_MISMATCH"),
                 (0, "sourceGroupId", "S02", "SOURCE_GROUP_MISMATCH"),
                 (0, "batchId", None, "FIELD_TYPE"),
                 (0, "extra", "x", "UNEXPECTED_FIELD"),
                 (1, "review", "", "FIELD_TYPE"),
                 (1, "coverage", [], "WRONG_PAYLOAD"),
                 (2, "review", None, "FIELD_TYPE"),
                 (2, "extra", True, "UNEXPECTED_FIELD")]
        for index, field, value, code in cases:
            with self.subTest(index=index, field=field):
                data = fixture()
                list(data.values())[index][field] = value
                codes = {d["code"] for d in validate_artifacts(data)[0]}
                self.assertIn(code, codes)
                if index == 1:
                    self.assertIn("TARGET_RESOLUTION", codes)
                else:
                    self.assertTrue({"ACCOUNT_SUPPORT", "REQUIRED_SUPPORT"} <= codes)

    def test_envelope_and_nested_item_isolation(self):
        raw, records, mappings = self.data.values()
        other_raw = deepcopy(raw)
        other_raw.update(batchId="other", schemaVersion="2.0.0")
        other_raw["occurrences"][0]["rawId"] = "RAW-S01-002"
        self.data["audit/findings/raw/S01/batch-002.json"] = other_raw
        other_record = deepcopy(records)
        other_record.update(review="")
        other_record["records"][0]["id"] = "CAF-10001"
        self.data["audit/findings/canonical/records/batch-002.json"] = other_record
        other_mapping = deepcopy(mappings)
        other_mapping.update(schemaVersion="2.0.0")
        other_mapping["coverage"][0]["rawId"] = "RAW-S01-002"
        other_mapping["coverage"][0]["edges"][0]["target"] = "CAF-10001"
        self.data["audit/findings/canonical/mappings/S01/batch-002.json"] = other_mapping
        raw["occurrences"].append(None)
        raw["recordCount"] = 2
        records["records"].append(None)
        mappings["coverage"].append(None)
        codes = {d["code"] for d in self.diagnostics()}
        self.assertEqual(codes, {"UNSUPPORTED_VERSION", "FIELD_TYPE"})

    def test_raw_alias_collision_order_and_group(self):
        for spellings in (("RAW-S01-001", "RAW-S01-0001"),
                          ("RAW-S01-001", "RAW-S01-0001", "RAW-S01-00001"),
                          ("RAW-S01-001", "RAW-S01-001")):
            for ordered in (spellings, tuple(reversed(spellings))):
                with self.subTest(ordered=ordered):
                    data = fixture()
                    raw, records, mappings = data.values()
                    raw["occurrences"] = [dict(self.raw, rawId=key) for key in ordered]
                    raw["occurrences"].append(dict(self.raw, rawId="RAW-S01-002"))
                    raw["recordCount"] = len(raw["occurrences"])
                    record = dict(deepcopy(self.record), id="CAF-10001")
                    records["records"].append(record)
                    entry = deepcopy(self.entry)
                    entry["rawId"] = "RAW-S01-002"
                    entry["edges"][0]["target"] = record["id"]
                    mappings["coverage"].append(entry)
                    issues = [(d["code"], d["pointer"]) for d in validate_artifacts(data)[0]]
                    self.assertIn(("RAW_RESOLUTION", "/coverage/0/rawId"), issues)
                    for index in range(len(ordered)):
                        self.assertIn(("DUPLICATE_RAW_SEQUENCE", f"/occurrences/{index}/rawId"), issues)
                    self.assertIn(("ACCOUNT_SUPPORT", "/records/0/historical/0"), issues)
                    self.assertIn(("REQUIRED_SUPPORT", "/records/0/historical"), issues)
                    self.assertNotIn(("RAW_RESOLUTION", "/coverage/1/rawId"), issues)
                    self.assertNotIn(("ACCOUNT_SUPPORT", "/records/1/historical/0"), issues)
                    self.assertNotIn(("REQUIRED_SUPPORT", "/records/1/historical"), issues)
                    for index, key in enumerate(ordered):
                        if key != "RAW-S01-001":
                            self.assertIn(("RAW_ID_FORMAT", f"/occurrences/{index}/rawId"), issues)

    def test_raw_alias_collision_across_artifacts(self):
        for alias_first in (False, True):
            with self.subTest(alias_first=alias_first):
                data = fixture()
                raw = next(iter(data.values()))
                other = deepcopy(raw)
                other["batchId"] = "other"
                (raw if alias_first else other)["occurrences"][0]["rawId"] = "RAW-S01-0001"
                data["audit/findings/raw/S01/batch-002.json"] = other
                codes = {d["code"] for d in validate_artifacts(data)[0]}
                self.assertEqual(codes, {"RAW_ID_FORMAT", "DUPLICATE_RAW_SEQUENCE",
                                         "RAW_RESOLUTION", "ACCOUNT_SUPPORT", "REQUIRED_SUPPORT"})

    def test_mistyped_duplicate_edge_keys(self):
        from decimal import Decimal
        for index, invalid in ((0, False), (1, True), (0, Decimal("0.0")),
                               (1, Decimal("1e0"))):
            for reverse in (False, True):
                with self.subTest(index=index, invalid=invalid, reverse=reverse):
                    data = fixture()
                    _, records, mappings = data.values()
                    record = records["records"][0]
                    edges = mappings["coverage"][0]["edges"]
                    if index == 1:
                        record["historical"].append(dict(record["historical"][0], account="second account"))
                        edges.append(dict(edges[0], accountIndex=1))
                    edges.append(dict(edges[index], accountIndex=invalid))
                    if reverse:
                        edges.reverse()
                    issues = validate_artifacts(data)[0]
                    self.assertEqual([d["code"] for d in issues], ["FIELD_TYPE"])
                    self.assertTrue(issues[0]["pointer"].endswith("/accountIndex"))

    def test_mistyped_selector_and_prior_duplicate_keys(self):
        from decimal import Decimal
        self.raw["compoundParts"] = ["part"]
        self.edge["selector"] = {"type": "PART", "index": 0}
        for bad in (False, Decimal("0.0")):
            with self.subTest(bad=bad):
                self.entry["edges"] = [self.edge, dict(self.edge, selector={"type": "PART", "index": bad})]
                self.assertEqual([d["code"] for d in self.diagnostics()], ["FIELD_TYPE"])
        self.entry["edges"] = [self.edge, dict(self.edge, prior=None)]
        self.assertEqual({d["code"] for d in self.diagnostics()}, {"FIELD_TYPE", "PROHIBITED_FIELD"})

    def test_duplicate_key_with_invalid_non_key_field(self):
        self.entry["edges"].append(dict(self.edge, rationale=""))
        codes = [d["code"] for d in self.diagnostics()]
        self.assertEqual(codes.count("DUPLICATE_EDGE"), 2)
        self.assertIn("ACCOUNT_SUPPORT", codes)
        self.assertIn("REQUIRED_SUPPORT", codes)

    def test_duplicate_batch_envelopes_excluded_in_both_orders(self):
        for original_first in (False, True):
            with self.subTest(original_first=original_first):
                data = fixture()
                raw = next(iter(data.values()))
                other = deepcopy(raw)
                (other if original_first else raw)["occurrences"][0]["rawId"] = "RAW-S01-002"
                data["audit/findings/raw/S01/batch-002.json"] = other
                codes = [d["code"] for d in validate_artifacts(data)[0]]
                self.assertEqual(codes.count("DUPLICATE_BATCH_ID"), 2)
                self.assertTrue({"RAW_RESOLUTION", "ACCOUNT_SUPPORT", "REQUIRED_SUPPORT"} <= set(codes))

    def test_missing_envelope_fields_exclude_evidence(self):
        for index, field, expected in ((0, "schemaVersion", "RAW_RESOLUTION"),
                                       (1, "review", "TARGET_RESOLUTION"),
                                       (2, "schemaVersion", "ACCOUNT_SUPPORT")):
            with self.subTest(index=index, field=field):
                data = fixture()
                del list(data.values())[index][field]
                codes = {d["code"] for d in validate_artifacts(data)[0]}
                self.assertIn("REQUIRED_FIELD", codes)
                self.assertIn(expected, codes)

    def test_raw_sequence_groups_are_distinct(self):
        raw = next(iter(self.data.values()))
        other = deepcopy(raw)
        other.update(batchId="other", sourceGroupId="S02")
        other["occurrences"] = [{"rawId": "RAW-S02-001", "sourceReferences": [{"sourceId": "S02"}]}]
        self.data["audit/findings/raw/S02/batch-001.json"] = other
        self.assertEqual(self.diagnostics(), [])

    def test_distinct_valid_edge_scope_and_selector(self):
        self.raw["compoundParts"] = ["part"]
        self.entry["edges"].extend([dict(self.edge, scope="other"),
                                    dict(self.edge, selector={"type": "PART", "index": 0})])
        self.assertEqual(self.diagnostics(), [])
