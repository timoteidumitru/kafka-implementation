"""Contract boundary tests for authoritative records and mappings."""
from copy import deepcopy
from decimal import Decimal
import unittest

from test_validation import fixture
from validation import validate_artifacts


class StructureTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        _, records, mappings = self.data.values()
        self.record = records["records"][0]
        self.entry = mappings["coverage"][0]
        self.edge = self.entry["edges"][0]

    def assert_violation(self, pointer, code):
        diagnostics, _ = validate_artifacts(self.data)
        self.assertIn((pointer, code),
                      [(item["pointer"], item["code"]) for item in diagnostics])

    def test_closed_required_and_types(self):
        del self.record["assertion"]
        self.record["implementation"]["x/~"] = True
        self.record["components"] = ["ORDER", "ORDER"]
        self.record["scope"] = " "
        self.record["concern"] = "state"
        self.assert_violation("/records/0/assertion", "REQUIRED_FIELD")
        self.assert_violation("/records/0/implementation/x~1~0", "UNEXPECTED_FIELD")
        self.assert_violation("/records/0/components/1", "DUPLICATE_ITEM")
        self.assert_violation("/records/0/scope", "FIELD_TYPE")
        self.assert_violation("/records/0/concern", "FIELD_TYPE")

    def test_nested_account_types(self):
        self.record["historical"] = [{"baseline": None, "basis": "E"}]
        self.assert_violation("/records/0/historical/0/baseline", "FIELD_TYPE")
        self.assert_violation("/records/0/historical/0/account", "REQUIRED_FIELD")
        self.assert_violation("/records/0/historical/0/basis", "FIELD_TYPE")

    def test_issue_boundaries(self):
        for invalid in (True, 7, 13, Decimal("8.0")):
            with self.subTest(invalid=invalid):
                self.record["issues"] = [{"number": invalid, "role": "SCOPE",
                                           "source": "ref", "rationale": "reason"}]
                self.assert_violation("/records/0/issues/0/number", "FIELD_TYPE")

    def test_array_cardinality(self):
        self.record["historical"] = []
        self.record["governance"] = []
        self.assert_violation("/records/0/historical", "FIELD_TYPE")
        self.assert_violation("/records/0/governance", "FIELD_TYPE")

    def test_kind_requirements(self):
        self.record["kind"] = "RISK_HYPOTHESIS"
        self.assert_violation("/records/0/uncertainty", "REQUIRED_FIELD")
        self.assert_violation("/records/0/historical", "HISTORICAL_BASIS")

    def test_decision_conditions(self):
        self.record["kind"] = "DECISION_QUESTION"
        self.record["uncertainty"] = "criteria"
        self.record["historical"][0]["basis"] = "PROPOSAL"
        self.assert_violation("/records/0/approval", "REQUIRED_FIELD")
        self.record["approval"] = "REJECTED"
        self.assert_violation("/records/0/decisionRef", "REQUIRED_FIELD")
        self.record["kind"] = "DEFICIENCY"
        self.assert_violation("/records/0/approval", "PROHIBITED_FIELD")

    def test_assessments_and_disposition(self):
        self.record["implementation"] = {"state": "SUPPORTED"}
        self.record["runtime"]["limits"] = "extra"
        self.record["disposition"] = "PLANNED"
        for key in ("baseline", "evidence", "limits"):
            self.assert_violation("/records/0/implementation/" + key, "REQUIRED_FIELD")
        self.assert_violation("/records/0/runtime/limits", "PROHIBITED_FIELD")
        self.assert_violation("/records/0/dispositionRef", "REQUIRED_FIELD")
        self.record["disposition"] = "UNDECIDED"
        self.record["dispositionRef"] = "ref"
        self.assert_violation("/records/0/dispositionRef", "PROHIBITED_FIELD")

    def test_unknown_component_alone(self):
        self.record["components"].append("UNKNOWN")
        self.assert_violation("/records/0/components", "COMPONENT_COMBINATION")

    def test_link_shape_and_lifecycle(self):
        self.record["lifecycle"] = "MERGED"
        self.assert_violation("/records/0/links", "SUCCESSOR_CARDINALITY")
        self.record["links"] = [{"type": "DEPENDS_ON", "target": "CAF-0002",
                                 "scope": "scope", "rationale": "reason", "evidence": ["ref"],
                                 "accounts": [{"later": True, "earlier": 0}]}]
        self.assert_violation("/records/0/links/0/accounts", "PROHIBITED_FIELD")
        self.assert_violation("/records/0/links/0/accounts/0/later", "FIELD_TYPE")

    def test_valid_assessed_decision(self):
        self.record.update(kind="DECISION_QUESTION", approval="APPROVED", decisionRef="ref",
                           uncertainty="criteria", disposition="COMPLETED", dispositionRef="ref")
        self.record["historical"][0]["basis"] = "PROPOSAL"
        self.edge["basis"] = "PROPOSAL"
        self.record["implementation"] = {"state": "SUPPORTED", "baseline": "revision",
                                         "evidence": ["ref"], "limits": "limits"}
        self.assertEqual(validate_artifacts(self.data)[0], [])

    def test_disposition_matrix(self):
        residual = [{"selector": {"type": "WHOLE"}, "reason": "unknown", "next": "investigate"}]
        raw, _, mappings = self.data.values()
        raw["occurrences"].append(dict(raw["occurrences"][0], rawId="RAW-S01-002"))
        raw["recordCount"] = 2
        mappings["coverage"].append(dict(deepcopy(self.entry), rawId="RAW-S01-002"))
        for disposition, roles, has_residual, valid in (
            ("MAPPED", ["SUPPORTS"], False, True),
            ("MAPPED", ["CONTEXT"], False, False),
            ("MAPPED", ["SUPPORTS"], True, False),
            ("PARTIALLY_MAPPED", ["SUPPORTS", "CONTEXT"], True, True),
            ("PARTIALLY_MAPPED", ["SUPPORTS"], False, False),
            ("PARTIALLY_MAPPED", ["CONTEXT"], True, False),
            ("CONTEXT_ONLY", ["CONTEXT"], False, True),
            ("CONTEXT_ONLY", [], False, False),
            ("CONTEXT_ONLY", ["SUPPORTS"], False, False),
            ("NO_STANDALONE_CONCERN", [], False, True),
            ("NO_STANDALONE_CONCERN", ["CONTEXT"], False, False),
            ("UNRESOLVED", [], True, True),
            ("UNRESOLVED", ["CONTEXT"], True, True),
            ("UNRESOLVED", ["SUPPORTS"], True, False),
            ("UNRESOLVED", [], False, False),
        ):
            with self.subTest(disposition=disposition, roles=roles, residual=has_residual):
                self.entry["disposition"] = disposition
                self.entry.pop("edges", None)
                self.entry.pop("residual", None)
                if roles:
                    self.entry["edges"] = [dict(self.edge, role=role) for role in roles]
                if has_residual:
                    self.entry["residual"] = deepcopy(residual)
                diagnostics, _ = validate_artifacts(self.data)
                self.assertEqual(not diagnostics, valid, diagnostics)

    def test_remainder_shape(self):
        self.entry["disposition"] = "UNRESOLVED"
        del self.entry["edges"]
        self.entry["residual"] = [{"selector": {"type": "WHOLE"}, "reason": "", "gaps": ["ME-06"],
                                   "extra": 1}]
        self.assert_violation("/coverage/0/residual/0/reason", "FIELD_TYPE")
        self.assert_violation("/coverage/0/residual/0/next", "REQUIRED_FIELD")
        self.assert_violation("/coverage/0/residual/0/gaps/0", "FIELD_TYPE")
        self.assert_violation("/coverage/0/residual/0/extra", "UNEXPECTED_FIELD")

    def test_edge_required_and_enums(self):
        del self.edge["provenance"]
        self.edge.update(strength="FINDING", dependence="DIRECT", basis="E",
                         accountIndex=True, extra=1)
        self.assert_violation("/coverage/0/edges/0/provenance", "REQUIRED_FIELD")
        for key in ("strength", "dependence", "basis", "accountIndex"):
            self.assert_violation("/coverage/0/edges/0/" + key, "FIELD_TYPE")
        self.assert_violation("/coverage/0/edges/0/extra", "UNEXPECTED_FIELD")

    def test_edge_conditional_fields(self):
        self.edge.update(role="SUPERSEDES", dependence="DERIVED")
        for key in ("scopeOfChange", "prior", "origins"):
            self.assert_violation("/coverage/0/edges/0/" + key, "REQUIRED_FIELD")
        self.edge.update(scopeOfChange="scope", prior=0, origins=["ref"])
        self.assert_violation("/coverage/0/edges/0/prior", "PRIOR_ACCOUNT")
        self.edge.update(role="SUPPORTS", dependence="UNKNOWN")
        for key in ("scopeOfChange", "prior", "origins"):
            self.assert_violation("/coverage/0/edges/0/" + key, "PROHIBITED_FIELD")

    def test_edge_integer_bounds(self):
        for invalid in (-1, True, Decimal("1.0"), "1"):
            with self.subTest(invalid=invalid):
                self.edge["accountIndex"] = invalid
                self.assert_violation("/coverage/0/edges/0/accountIndex", "FIELD_TYPE")

    def test_selector_shapes(self):
        cases = [
            ({"type": "WHOLE", "index": 0}, "/index", "UNEXPECTED_FIELD"),
            ({"type": "PART"}, "/index", "REQUIRED_FIELD"),
            ({"type": "PART", "index": -1}, "/index", "FIELD_TYPE"),
            ({"type": "PART", "index": True}, "/index", "FIELD_TYPE"),
            ({"type": "TEXT", "pointer": "#/text", "start": 0, "end": 1, "quote": "x"},
             "/pointer", "FIELD_TYPE"),
            ({"type": "TEXT", "pointer": "/bad~2", "start": 0, "end": 1, "quote": "x"},
             "/pointer", "FIELD_TYPE"),
            ({"type": "TEXT", "pointer": "/text", "start": 1, "end": 1, "quote": "x"},
             "/end", "SELECTOR_INTERVAL"),
            ({"type": "TEXT", "pointer": "/text", "start": 0, "end": 0, "quote": "x"},
             "/end", "FIELD_TYPE"),
            ({"type": "TEXT", "pointer": "/text", "start": 0, "end": 1},
             "/quote", "REQUIRED_FIELD"),
            ({"type": "other"}, "/type", "FIELD_TYPE"),
        ]
        for selector, suffix, code in cases:
            with self.subTest(selector=selector):
                self.edge["selector"] = selector
                self.assert_violation("/coverage/0/edges/0/selector" + suffix, code)

    def test_selector_resolution_enabled(self):
        for selector, suffix, code in (
            ({"type": "PART", "index": 999}, "/index", "PART_RESOLUTION"),
            ({"type": "TEXT", "pointer": "/unknown~1~0", "start": 0,
              "end": 99, "quote": "unresolved"}, "/pointer", "TEXT_RESOLUTION"),
        ):
            self.edge["selector"] = selector
            self.edge["accountIndex"] = 999
            self.assert_violation("/coverage/0/edges/0/selector" + suffix, code)
            self.assert_violation("/coverage/0/edges/0/accountIndex", "ACCOUNT_INDEX")

    def test_remainder_selector(self):
        self.entry.update(disposition="UNRESOLVED", residual=[
            {"selector": {"type": "PART"}, "reason": "unknown", "next": "investigate"}])
        del self.entry["edges"]
        self.assert_violation("/coverage/0/residual/0/selector/index", "REQUIRED_FIELD")

    def test_duplicate_edges(self):
        self.entry["edges"].append(dict(self.edge, rationale="different"))
        self.assert_violation("/coverage/0/edges/1", "DUPLICATE_EDGE")

    def test_link_local_identity_rules(self):
        link = {"type": "OVERLAPS", "target": "CAF-0002", "scope": "scope",
                "rationale": "reason", "evidence": ["ref"]}
        self.record["links"] = [link, dict(link, rationale="another")]
        self.assert_violation("/records/0/links/0/target", "LINK_OWNER")
        self.assert_violation("/records/0/links/1", "DUPLICATE_LINK")
        link["target"] = self.record["id"]
        self.assert_violation("/records/0/links/0/target", "SELF_LINK")

    def test_split_requires_distinct_successor_targets(self):
        link = {"type": "SPLIT_INTO", "target": "CAF-0002", "scope": "scope",
                "rationale": "reason", "evidence": ["ref"]}
        self.record.update(lifecycle="SPLIT", links=[link, dict(link, scope="other")])
        self.assert_violation("/records/0/links", "SUCCESSOR_CARDINALITY")

    def test_nested_diagnostic_rendering(self):
        from test_validation import HumanDiagnosticTests
        from validate import new_report
        property_name = "x/~\n\u2603\x1b"
        self.edge[property_name] = True
        diagnostics, _ = validate_artifacts(self.data)
        report = new_report()
        report.update(status="FAIL", diagnostics=diagnostics)
        self.assertEqual(diagnostics[0]["pointer"], "/coverage/0/edges/0/x~1~0\n\u2603\x1b")
        render = HumanDiagnosticTests().render
        import json
        self.assertEqual(json.loads(render(report, "json")), report)
        self.assertIn(br"x~1~0\n\u2603\u001b", render(report, "human"))

    def test_all_record_kind_boundaries(self):
        for kind, required, basis in (
            ("DEFICIENCY", ("mechanism", "consequence"), "FINDING"),
            ("SAFEGUARD", ("mechanism", "consequence"), "OBSERVATION"),
            ("SAFEGUARD", ("mechanism", "consequence"), "REMEDIATION"),
            ("RISK_HYPOTHESIS", ("mechanism", "consequence", "uncertainty"), "HYPOTHESIS"),
            ("VERIFICATION_GAP", ("uncertainty", "consequence"), "GAP"),
            ("IMPROVEMENT", ("mechanism", "consequence"), "PROPOSAL"),
            ("DECISION_QUESTION", ("consequence", "uncertainty"), "PROPOSAL"),
        ):
            with self.subTest(kind=kind, basis=basis):
                self.record["kind"] = kind
                self.record["historical"][0]["basis"] = basis
                self.edge["basis"] = basis
                for key in ("mechanism", "consequence", "uncertainty", "approval"):
                    self.record.pop(key, None)
                self.record.update({key: "detail" for key in required})
                if kind == "DECISION_QUESTION":
                    self.record["approval"] = "PENDING"
                self.assertEqual(validate_artifacts(self.data)[0], [])
                for key in required:
                    del self.record[key]
                    self.assert_violation("/records/0/" + key, "REQUIRED_FIELD")
                    self.record[key] = "detail"
                self.record["historical"][0]["basis"] = "INSUFFICIENT"
                self.assert_violation("/records/0/historical", "HISTORICAL_BASIS")

    def test_local_pair_bound(self):
        _, records, _ = self.data.values()
        earlier = deepcopy(self.record)
        earlier["id"] = "CAF-0002"
        records["records"].append(earlier)
        self.entry["edges"].append(dict(self.edge, target=earlier["id"]))
        self.record["links"] = [{"type": "SUPERSEDES", "target": "CAF-0002",
                                 "scope": "scope", "rationale": "reason", "evidence": ["ref"],
                                 "accounts": [{"later": 1, "earlier": 0}]}]
        self.assert_violation("/records/0/links/0/accounts/0/later", "ACCOUNT_INDEX")
        self.record["links"][0]["accounts"][0]["later"] = 0
        self.assertEqual(validate_artifacts(self.data)[0], [])

    def test_edge_positive_conditions_and_distinct_arrays(self):
        raw = next(iter(self.data.values()))
        raw["occurrences"][0]["compoundParts"] = ["historical claim"]
        self.record["historical"].append(dict(self.record["historical"][0], account="prior"))
        self.entry["edges"].extend([deepcopy(self.edge), dict(self.edge, accountIndex=1)])
        for role in ("DOCUMENTS_REMEDIATION", "DOCUMENTS_DEFERRAL", "SUPERSEDES"):
            with self.subTest(role=role):
                self.edge.update(role=role, scopeOfChange="scope", dependence="DERIVED",
                                 origins=["ref"], selector={"type": "PART", "index": 0})
                if role == "SUPERSEDES":
                    self.edge["prior"] = 1
                self.assertEqual(validate_artifacts(self.data)[0], [])
        self.edge["origins"] = ["ref", "ref"]
        self.assert_violation("/coverage/0/edges/0/origins/1", "DUPLICATE_ITEM")

    def test_issue_twelve_is_governance(self):
        self.record["issues"] = [{"number": 12, "role": "SCOPE",
                                   "source": "ref", "rationale": "reason"}]
        self.assert_violation("/records/0/issues/0/role", "ISSUE_ROLE")
        self.record["issues"][0]["role"] = "GOVERNANCE"
        self.assertEqual(validate_artifacts(self.data)[0], [])
