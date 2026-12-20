"""Snapshot relationship integrity through the normal validation entry point."""
from copy import deepcopy
import unittest

from test_validation import fixture
from validation import validate_artifacts


class RelationshipTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        _, batch, mapping = self.data.values()
        self.records = batch["records"]
        self.edges = mapping["coverage"][0]["edges"]
        self.records[0]["id"] = "CAF-0001"
        self.edges[0]["target"] = "CAF-0001"

    def record(self, number):
        identity = f"CAF-{number:04d}"
        record = deepcopy(self.records[0])
        record.update(id=identity, lifecycle="ACTIVE")
        record.pop("links", None)
        self.records.append(record)
        self.edges.append(dict(self.edges[0], target=identity))
        return record

    def link(self, owner, target, kind, **fields):
        owner.setdefault("links", []).append(dict(
            type=kind, target=target, scope="scope", rationale="reason",
            evidence=["ref"], **fields))

    def second_account(self, record):
        record["historical"].append(dict(record["historical"][0], account="second"))
        self.edges.append(dict(self.edges[0], target=record["id"], accountIndex=1))

    def step(self, record, later, prior):
        self.edges.append(dict(self.edges[0], target=record["id"], accountIndex=later,
                               role="SUPERSEDES", prior=prior, scopeOfChange="scope"))

    def validate(self):
        return validate_artifacts(self.data)[0]

    def assert_codes(self, *codes):
        self.assertCountEqual([d["code"] for d in self.validate()], codes)

    def test_dangling(self):
        self.link(self.records[0], "CAF-9999", "QUALIFIES")
        self.assert_codes("TARGET_RESOLUTION")

    def test_merge_multiplicity(self):
        a, b = self.records[0], self.record(2)
        a["lifecycle"] = "MERGED"
        self.link(a, b["id"], "MERGED_INTO")
        self.assert_codes("MERGE_PREDECESSOR_CARDINALITY")

    def test_dependency_cycle(self):
        a, b = self.records[0], self.record(2)
        self.link(a, b["id"], "DEPENDS_ON")
        self.link(b, a["id"], "DEPENDS_ON")
        self.assert_codes("DEPENDENCY_CYCLE")

    def test_identity_cycle(self):
        a, b = self.records[0], self.record(2)
        self.link(a, b["id"], "SUPERSEDES")
        self.link(b, a["id"], "SUPERSEDES")
        self.assert_codes("IDENTITY_SUPERSESSION_CYCLE")

    def test_combined_successor_cycle(self):
        a, b, c, d = self.records[0], self.record(2), self.record(3), self.record(4)
        a["lifecycle"] = c["lifecycle"] = "MERGED"
        b["lifecycle"] = "SPLIT"
        self.link(a, b["id"], "MERGED_INTO")
        self.link(c, b["id"], "MERGED_INTO")
        self.link(b, a["id"], "SPLIT_INTO")
        self.link(b, d["id"], "SPLIT_INTO")
        self.assert_codes("SUCCESSOR_CYCLE")

    def test_mapping_cycle(self):
        a = self.records[0]
        self.second_account(a)
        self.step(a, 0, 1)
        self.step(a, 1, 0)
        self.assert_codes("ACCOUNT_SUPERSESSION_CYCLE")

    def test_combined_account_cycle(self):
        a, b = self.records[0], self.record(2)
        self.second_account(a)
        self.second_account(b)
        self.link(a, b["id"], "SUPERSEDES", accounts=[{"later": 0, "earlier": 0}])
        self.link(b, a["id"], "SUPERSEDES", accounts=[{"later": 1, "earlier": 1}])
        self.step(b, 0, 1)
        self.step(a, 1, 0)
        self.assert_codes("IDENTITY_SUPERSESSION_CYCLE", "ACCOUNT_SUPERSESSION_CYCLE")
    def test_cross_batch_and_terminal_chain(self):
        a, b, c = self.records[0], self.record(2), self.record(3)
        b["lifecycle"] = "RETIRED"
        self.link(a, b["id"], "DEPENDS_ON")
        self.link(b, c["id"], "DEPENDS_ON")
        self.records.remove(b)
        self.data["audit/findings/canonical/records/batch-002.json"] = {
            "schemaVersion": "1.0.0", "review": "test", "records": [b]}
        self.assert_codes()
        self.link(c, a["id"], "DEPENDS_ON")
        self.assert_codes("DEPENDENCY_CYCLE")
        issue = self.validate()[0]
        self.assertEqual(issue["pointer"], "/records/1/links/0/target")
        self.assertIn("CAF-0001 -> CAF-0002 -> CAF-0003 -> CAF-0001", issue["message"])

    def test_all_relationship_types_missing(self):
        a = self.records[0]
        for kind in ("DEPENDS_ON", "QUALIFIES", "SUPERSEDES", "CONTRADICTS",
                     "OVERLAPS", "MERGED_INTO", "SPLIT_INTO"):
            with self.subTest(kind=kind):
                a["links"] = []
                a["lifecycle"] = {"MERGED_INTO": "MERGED", "SPLIT_INTO": "SPLIT"}.get(kind, "ACTIVE")
                self.link(a, "CAF-9999", kind)
                if kind == "SPLIT_INTO":
                    self.link(a, "CAF-9998", kind)
                self.assert_codes(*(["TARGET_RESOLUTION"] * len(a["links"])))

    def test_ambiguous_or_invalid_target(self):
        a, b = self.records[0], self.record(2)
        self.link(a, b["id"], "DEPENDS_ON")
        self.link(b, a["id"], "DEPENDS_ON")
        self.records.append(deepcopy(b))
        issues = self.validate()
        self.assertIn("DUPLICATE_CANONICAL_ID", [d["code"] for d in issues])
        self.assert_no_cycles(issues)
        self.assertTrue(any(d["pointer"] == "/records/0/links/0/target"
                            and d["code"] == "TARGET_RESOLUTION" for d in issues))
        self.records.pop()
        b["assertion"] = ""
        self.assert_no_cycles(self.validate())
        b["assertion"] = "valid"
        self.records.remove(b)
        self.data["audit/findings/canonical/records/batch-002.json"] = {
            "schemaVersion": "2.0.0", "review": "test", "records": [b]}
        self.assert_no_cycles(self.validate())

    def assert_no_cycles(self, issues):
        self.assertFalse(any(d["code"].endswith("_CYCLE") for d in issues), issues)

    def test_local_structure_excludes_graph_edges(self):
        a, b = self.records[0], self.record(2)
        self.link(a, b["id"], "DEPENDS_ON")
        self.link(b, a["id"], "DEPENDS_ON")
        self.link(a, a["id"], "DEPENDS_ON")
        issues = self.validate()
        self.assertIn("SELF_LINK", [d["code"] for d in issues])
        self.assert_no_cycles(issues)
        a["links"].pop()
        a["links"].append(deepcopy(a["links"][0]))
        issues = self.validate()
        self.assertIn("DUPLICATE_LINK", [d["code"] for d in issues])
        self.assert_no_cycles(issues)

    def test_numeric_ownership_and_overlap_triangle(self):
        a, b, c = self.records[0], self.record(9999), self.record(10000)
        self.link(a, b["id"], "OVERLAPS")
        self.link(a, c["id"], "OVERLAPS")
        self.link(b, c["id"], "OVERLAPS")
        self.link(c, a["id"], "QUALIFIES")
        self.link(a, b["id"], "DEPENDS_ON")
        self.link(b, a["id"], "SUPERSEDES")
        self.assert_codes()
        self.link(c, b["id"], "CONTRADICTS")
        self.assertIn("LINK_OWNER", [d["code"] for d in self.validate()])

    def test_converging_and_disconnected(self):
        a, b, c, d, e, f = [self.records[0]] + [self.record(i) for i in range(2, 7)]
        for source, target in ((a,b), (a,c), (b,d), (c,d), (e,f)):
            self.link(source, target["id"], "DEPENDS_ON")
        self.assert_codes()
        self.link(f, e["id"], "DEPENDS_ON")
        self.assert_codes("DEPENDENCY_CYCLE")
        self.assertEqual(self.validate()[0]["pointer"], "/records/5/links/0/target")

    def test_merge_and_split_valid_and_invalid(self):
        a, b, c, d, e = [self.records[0]] + [self.record(i) for i in range(2, 6)]
        for source in (a, b):
            source["lifecycle"] = "MERGED"
            self.link(source, c["id"], "MERGED_INTO")
        c["lifecycle"] = "SPLIT"
        self.link(c, d["id"], "SPLIT_INTO")
        self.link(c, e["id"], "SPLIT_INTO")
        self.assert_codes()
        b["links"].append(dict(b["links"][0], scope="other"))
        issues = self.validate()
        self.assertIn("SUCCESSOR_CARDINALITY", [d["code"] for d in issues])
        self.assertIn("MERGE_PREDECESSOR_CARDINALITY", [d["code"] for d in issues])
        c["links"][1]["target"] = d["id"]
        self.assertIn("SUCCESSOR_CARDINALITY", [d["code"] for d in self.validate()])

    def test_merge_only_cycle(self):
        a, b, c, d = [self.records[0]] + [self.record(i) for i in range(2, 5)]
        for source, target in ((a,b), (b,a), (c,a), (d,b)):
            source["lifecycle"] = "MERGED"
            self.link(source, target["id"], "MERGED_INTO")
        self.assert_codes("SUCCESSOR_CYCLE")

    def test_split_only_cycle(self):
        a, b, c = self.records[0], self.record(2), self.record(3)
        for source, target in ((a,b), (b,a)):
            source["lifecycle"] = "SPLIT"
            self.link(source, target["id"], "SPLIT_INTO")
            self.link(source, c["id"], "SPLIT_INTO")
        self.assert_codes("SUCCESSOR_CYCLE")

    def test_explicit_pair_cycle_and_invalid_pair(self):
        a, b = self.records[0], self.record(2)
        self.link(a, b["id"], "SUPERSEDES", accounts=[{"later": 0, "earlier": 0}])
        self.link(b, a["id"], "SUPERSEDES", accounts=[{"later": 0, "earlier": 0}])
        self.assert_codes("ACCOUNT_SUPERSESSION_CYCLE", "IDENTITY_SUPERSESSION_CYCLE")
        b["links"][0]["accounts"][0]["earlier"] = 5
        self.assert_codes("ACCOUNT_INDEX", "IDENTITY_SUPERSESSION_CYCLE")
        del b["links"][0]["accounts"]
        self.assert_codes("IDENTITY_SUPERSESSION_CYCLE")
        a["links"][0]["target"] = "CAF-9999"
        self.assert_codes("TARGET_RESOLUTION")
        self.assertEqual(self.validate()[0]["pointer"], "/records/0/links/0/target")

    def test_combined_acyclic_and_invalid_mapping_steps(self):
        a, b = self.records[0], self.record(2)
        self.second_account(a)
        self.second_account(b)
        self.link(a, b["id"], "SUPERSEDES", accounts=[{"later": 0, "earlier": 0}])
        self.link(b, a["id"], "SUPERSEDES", accounts=[{"later": 1, "earlier": 1}])
        self.step(b, 0, 1)
        self.assert_codes("IDENTITY_SUPERSESSION_CYCLE")
        self.step(a, 1, 0)
        self.assert_codes("IDENTITY_SUPERSESSION_CYCLE", "ACCOUNT_SUPERSESSION_CYCLE")
        last = deepcopy(self.edges[-1])
        for key, value, code in (("prior", 9, "ACCOUNT_INDEX"),
                                 ("selector", {"type": "PART", "index": 9}, "PART_RESOLUTION"),
                                 ("accountIndex", 9, "ACCOUNT_INDEX"),
                                 ("baseline", "wrong", "ACCOUNT_BASELINE")):
            with self.subTest(key=key):
                self.edges[-1] = dict(last, **{key: value})
                self.assert_codes("IDENTITY_SUPERSESSION_CYCLE", code)
        self.edges[-1] = last
        raw, _, mappings = self.data.values()
        mappings["coverage"].append(deepcopy(mappings["coverage"][0]))
        self.assertNotIn("ACCOUNT_SUPERSESSION_CYCLE", [d["code"] for d in self.validate()])
        mappings["coverage"].pop()
        raw["occurrences"].append(deepcopy(raw["occurrences"][0]))
        raw["recordCount"] = 2
        self.assertNotIn("ACCOUNT_SUPERSESSION_CYCLE", [d["code"] for d in self.validate()])

    def test_stable_eligibility_and_order(self):
        a, b = self.records[0], self.record(2)
        self.link(a, b["id"], "DEPENDS_ON")
        self.link(b, a["id"], "DEPENDS_ON")
        self.link(a, b["id"], "SUPERSEDES")
        self.link(b, a["id"], "SUPERSEDES")
        self.link(a, "CAF-9999", "QUALIFIES")
        self.assert_codes("TARGET_RESOLUTION", "DEPENDENCY_CYCLE", "IDENTITY_SUPERSESSION_CYCLE")
        original = self.validate()
        self.data = dict(reversed(list(self.data.items())))
        self.assertEqual(self.validate(), original)

    def test_long_chain(self):
        previous = self.records[0]
        for number in range(2, 1101):
            record = self.record(number)
            self.link(previous, record["id"], "DEPENDS_ON")
            previous = record
        self.assert_codes()
        self.link(previous, self.records[0]["id"], "DEPENDS_ON")
        self.assert_codes("DEPENDENCY_CYCLE")
        self.assertEqual(self.validate()[0]["pointer"], "/records/1099/links/0/target")

    def test_accepted_population(self):
        from test_validation import ROOT
        from validate import validate_repository
        code, report = validate_repository(ROOT)
        self.assertEqual(code, 0, report["diagnostics"])
        self.assertEqual(report["historical_verification"]["status"], "NOT_RUN")
        expected = {
            "canonical_identities": 114, "active_identities": 114,
            "historical_accounts": 143, "evidence_mapping_edges": 149,
            "canonical_relationships": 21, "evidence_supersession_edges": 0,
            "explicit_supersession_pairs": 4,
            "relationship_types": {
                "OVERLAPS": 12, "QUALIFIES": 7, "DEPENDS_ON": 1, "SUPERSEDES": 1,
                "CONTRADICTS": 0, "MERGED_INTO": 0, "SPLIT_INTO": 0},
            "historical_raw_occurrences": 1669, "coverage_entries": 50,
            "historical_occurrences_outside_coverage": 1619,
            "authoritative_record_batches": 3, "authoritative_mapping_batches": 12,
            "authoritative_amendment_files": 0,
        }
        for name, count in expected.items():
            with self.subTest(name=name):
                self.assertEqual(report["population"][name], count)

    def test_history_status_and_relationship_failure(self):
        import json
        from unittest.mock import patch
        import test_historical
        from validate import validate_repository

        # Reuse the disposable pinned-history fixture from the historical suite.
        history = test_historical.HistoricalTests("test_clean_lf_and_read_only")
        self.addCleanup(history.doCleanups)
        history.setUp()
        path = "audit/findings/canonical/records/batch-001.json"
        batch = json.loads(history.read(path))
        self.link(batch["records"][0], "CAF-9999", "DEPENDS_ON")
        history.write(path, (json.dumps(batch) + "\n").encode())
        with patch("historical.COMMIT", history.commit), patch("historical.TREE", history.tree):
            for requested, state in ((False, "NOT_RUN"), (True, "VERIFIED")):
                code, report = validate_repository(history.root, requested)
                self.assertEqual(code, 1)
                self.assertEqual(report["historical_verification"]["status"], state)
                self.assertEqual([d["code"] for d in report["diagnostics"]], ["TARGET_RESOLUTION"])
            with patch("historical.COMMIT", "0" * 40):
                code, report = validate_repository(history.root, True)
                self.assertEqual(code, 2)
                self.assertEqual(report["historical_verification"]["status"], "ERROR")
                self.assertIn("TARGET_RESOLUTION", [d["code"] for d in report["diagnostics"]])

    def test_valid_account_composition(self):
        a, b = self.records[0], self.record(2)
        self.second_account(a)
        self.second_account(b)
        self.step(a, 1, 0)
        self.link(a, b["id"], "SUPERSEDES", accounts=[{"later": 0, "earlier": 1}])
        self.step(b, 1, 0)
        self.assert_codes()

    def test_cycle_locations_and_adjacency_order(self):
        from relationships import report_cycle
        from validation import ArtifactChecks
        edges = [
            ("CAF-0001", "CAF-0002", "records/a.json", "/records/0/links/0/target"),
            ("CAF-0002", "CAF-0001", "records/b.json", "/records/0/links/0/target"),
            ("CAF-0001", "CAF-0003", "records/a.json", "/records/0/links/1/target"),
            ("CAF-0003", "CAF-0001", "records/c.json", "/records/0/links/0/target"),
        ]
        first, second = [], []
        report_cycle(edges, "DEPENDENCY_CYCLE", first, ArtifactChecks)
        report_cycle(reversed(edges), "DEPENDENCY_CYCLE", second, ArtifactChecks)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 1)
        self.assertEqual(first[0]["path"], "records/b.json")
        self.assertEqual(first[0]["pointer"], "/records/0/links/0/target")

    def test_mapping_cycle_location_and_duplicate_step_exclusion(self):
        a = self.records[0]
        self.second_account(a)
        self.step(a, 0, 1)
        self.step(a, 1, 0)
        issue = self.validate()[0]
        self.assertEqual(issue["code"], "ACCOUNT_SUPERSESSION_CYCLE")
        self.assertEqual(issue["path"], "audit/findings/canonical/mappings/S01/batch-001.json")
        self.assertEqual(issue["pointer"], "/coverage/0/edges/3")
        self.edges.append(deepcopy(self.edges[-1]))
        self.assert_codes("DUPLICATE_EDGE", "DUPLICATE_EDGE")
