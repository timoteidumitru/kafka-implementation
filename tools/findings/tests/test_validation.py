"""Regression tests for the bounded findings validator."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1]
ROOT = TOOL.parents[1]
sys.path.insert(0, str(TOOL))

from artifacts import load_json


class StrictLoadingTests(unittest.TestCase):
    def test_valid_json(self):
        self.assertEqual(load_json(b'{"x": 1}\n', "records"), {"x": 1})
        self.assertEqual(load_json(b'{"x": 1}\r\n', "raw"), {"x": 1})
        self.assertEqual(load_json(br'{"x":"\ud83d\ude00"}' + b'\n', "records"),
                         {"x": "\U0001f600"})

    def test_invalid_json(self):
        for data in (
            b'{\n', b'{"x":1,"x":2}\n', b'{"x":{"y":1,"y":2}}\n',
            br'{"x":1,"\u0078":2}' + b'\n', b'{"x":"\xff"}\n',
            br'{"x":"\ud800"}' + b'\n', br'{"\udfff":1}' + b'\n',
            b'{"x":NaN}\n', b'{"x":Infinity}\n', b'{"x":-Infinity}\n',
            b'{} garbage\n', b'\xef\xbb\xbf{}\n', b'{}\r\n', b'{}',
        ):
            with self.subTest(data=data), self.assertRaises(ValueError):
                load_json(data, "records")


class ClassificationTests(unittest.TestCase):
    def test_paths(self):
        from artifacts import classify
        cases = {
            "raw/S01/batch-001.json": "raw",
            "canonical/records/batch-1000.json": "records",
            "canonical/mappings/S12/batch-002.json": "mappings",
            "canonical/amendments/change-001.json": "amendments",
            "canonical/pilot/fragments.json": "pilot",
            "canonical/pilot/other.json": None,
            "canonical/records/batch-0001.json": None,
            "canonical/mappings/S13/batch-001.json": None,
            "canonical/records/nested/batch-001.json": None,
            "raw/S01/other.json": None,
            "canonical/records/batch-000.json": None,
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(classify("audit/findings/" + path), expected)


def raw_batch(raw_id="RAW-S01-001"):
    return {
        "schemaVersion": "1.0.0", "batchId": "S01-batch-001",
        "assignmentId": "test", "sourceGroupId": "S01",
        "originalReportReference": "report.txt", "originalReportSha256": "0" * 64,
        "extractionCommit": None, "persistenceBaseCommit": None,
        "continuationCommit": None, "reviewReference": None,
        "coverage": "test", "limitations": [], "recordCount": 1,
        "occurrences": [{"rawId": raw_id, "sourceReferences": [{"sourceId": "S01"}]}],
    }


def canonical_batch(payload, items):
    return {"schemaVersion": "1.0.0", "review": "test", payload: items}


def fixture():
    return {
        "audit/findings/raw/S01/batch-001.json": raw_batch(),
        "audit/findings/canonical/records/batch-001.json":
            canonical_batch("records", [{
                "id": "CAF-10000", "kind": "DEFICIENCY", "assertion": "shortfall",
                "components": ["ORDER"], "concern": "STATE", "scope": "scope",
                "significance": "significance", "mechanism": "mechanism",
                "consequence": "consequence",
                "historical": [{"baseline": "baseline", "account": "account",
                                "basis": "FINDING"}],
                "implementation": {"state": "NOT_ASSESSED"},
                "runtime": {"state": "NOT_ASSESSED"},
                "disposition": "UNDECIDED", "lifecycle": "ACTIVE",
            }]),
        "audit/findings/canonical/mappings/S01/batch-001.json":
            canonical_batch("coverage", [{"rawId": "RAW-S01-001", "disposition": "MAPPED",
                                          "rationale": "reason", "edges": [{
                                              "target": "CAF-10000", "selector": {"type": "WHOLE"},
                                              "role": "SUPPORTS", "rationale": "reason",
                                              "scope": "scope", "accountIndex": 0,
                                              "baseline": "baseline", "basis": "FINDING",
                                              "provenance": ["ref"], "strength": "DIRECT",
                                              "dependence": "ORIGINAL",
                                          }]}]),
    }


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        from validation import validate_artifacts
        self.validate = validate_artifacts
        self.data = fixture()
        self.raw, self.records, self.mapping = self.data.values()

    def assert_code(self, code):
        diagnostics, _ = self.validate(self.data)
        self.assertIn(code, [item["code"] for item in diagnostics])

    def test_valid(self):
        self.assertEqual(self.validate(self.data)[0], [])

    def test_versions(self):
        self.raw["schemaVersion"] = "2.0.0"
        self.assert_code("UNSUPPORTED_VERSION")

    def test_missing_batch_field(self):
        del self.raw["batchId"]
        self.assert_code("REQUIRED_FIELD")

    def test_wrong_envelope(self):
        self.records["coverage"] = []
        self.assert_code("WRONG_PAYLOAD")

    def test_wrong_types(self):
        self.raw["recordCount"] = True
        self.assert_code("FIELD_TYPE")

    def test_missing_identity(self):
        del self.records["records"][0]["id"]
        self.assert_code("REQUIRED_FIELD")

    def test_raw_format(self):
        for raw_id in ("RAW-S01-000", "RAW-S01-0001", "RAW-S13-001", "RAW-S01-１２３"):
            with self.subTest(raw_id=raw_id):
                self.raw["occurrences"][0]["rawId"] = raw_id
                self.assert_code("RAW_ID_FORMAT")

    def test_canonical_format(self):
        for identity in ("CAF-0000", "CAF-00001", "CAF-123", "CAF-１２３４"):
            with self.subTest(identity=identity):
                self.records["records"][0]["id"] = identity
                self.assert_code("CANONICAL_ID_FORMAT")

    def test_raw_duplicate(self):
        self.raw["occurrences"] *= 2
        self.raw["recordCount"] = 2
        self.assert_code("DUPLICATE_RAW_ID")
        self.assert_code("DUPLICATE_RAW_SEQUENCE")

    def test_duplicate_batch_id(self):
        self.data["audit/findings/raw/S01/batch-002.json"] = raw_batch("RAW-S01-002")
        self.assert_code("DUPLICATE_BATCH_ID")

    def test_duplicate_canonical(self):
        self.data["audit/findings/canonical/records/batch-002.json"] = self.records
        self.assert_code("DUPLICATE_CANONICAL_ID")

    def test_duplicate_coverage(self):
        self.data["audit/findings/canonical/mappings/S01/batch-002.json"] = self.mapping
        self.assert_code("DUPLICATE_COVERAGE")

    def test_raw_count(self):
        self.raw["recordCount"] = 2
        self.assert_code("RAW_COUNT_MISMATCH")

    def test_group(self):
        self.raw["sourceGroupId"] = "S02"
        self.assert_code("SOURCE_GROUP_MISMATCH")

    def test_first_source_reference(self):
        self.raw["occurrences"][0]["sourceReferences"][0]["sourceId"] = "S02"
        self.assert_code("SOURCE_GROUP_MISMATCH")

    def test_dangling_raw(self):
        self.mapping["coverage"][0]["rawId"] = "RAW-S01-002"
        self.assert_code("UNKNOWN_RAW_ID")

    def test_dangling_canonical(self):
        self.mapping["coverage"][0]["edges"][0]["target"] = "CAF-9999"
        self.assert_code("UNKNOWN_CANONICAL_ID")

    def test_disposition(self):
        self.mapping["coverage"][0]["disposition"] = "INVALID"
        self.assert_code("COVERAGE_DISPOSITION")


class PopulationTests(unittest.TestCase):
    def test_counts_and_pilot(self):
        from validation import validate_artifacts
        data = fixture()
        data["audit/findings/canonical/pilot/fragments.json"] = {"records": [{"id": "CAF-10000"}]}
        raw = data["audit/findings/raw/S01/batch-001.json"]
        raw["occurrences"].append({"rawId": "RAW-S01-1000",
                                   "sourceReferences": [{"sourceId": "S01"}]})
        raw["recordCount"] = 2
        diagnostics, summary = validate_artifacts(data)
        self.assertEqual(diagnostics, [])
        self.assertEqual(summary["historical_raw_occurrences"], 2)
        self.assertEqual(summary["canonical_identities"], 1)
        self.assertEqual(summary["historical_occurrences_outside_coverage"], 1)
        self.assertEqual(summary["authoritative_json_files"], 2)
        self.assertEqual(summary["historical_pilot_fragments_json"], 1)

    def test_duplicate_and_dangling_do_not_inflate_coverage(self):
        from validation import validate_artifacts
        data = fixture()
        entries = data["audit/findings/canonical/mappings/S01/batch-001.json"]["coverage"]
        entries.extend([entries[0], {"rawId": "RAW-S01-999", "disposition": "UNRESOLVED"}])
        _, summary = validate_artifacts(data)
        self.assertEqual(summary["coverage_entries"], 3)
        self.assertEqual(summary["unique_valid_coverage_ids"], 1)
        self.assertEqual(summary["historical_occurrences_outside_coverage"], 0)
        self.assertEqual(summary["coverage_dispositions"]["UNRESOLVED"], 1)

    def test_unresolved_valid(self):
        from validation import validate_artifacts
        data = fixture()
        raw, _, mappings = data.values()
        raw["occurrences"].append(dict(raw["occurrences"][0], rawId="RAW-S01-002"))
        raw["recordCount"] = 2
        mappings["coverage"].append(
            {"rawId": "RAW-S01-002", "disposition": "UNRESOLVED",
             "rationale": "reason", "residual": [{"selector": {"type": "WHOLE"},
                                                  "reason": "unknown", "next": "investigate"}]})
        self.assertEqual(validate_artifacts(data)[0], [])


EXPECTED = {
    "historical_source_groups": 12, "historical_raw_batches": 12,
    "historical_raw_occurrences": 1669, "coverage_entries": 52,
    "canonical_identities": 116, "authoritative_record_batches": 4,
    "authoritative_mapping_batches": 13, "authoritative_amendment_files": 0,
    "authoritative_json_files": 17, "historical_pilot_fragments_json": 1,
    "all_canonical_json_files": 18, "historical_occurrences_outside_coverage": 1617,
    "coverage_dispositions": {"MAPPED": 49, "UNRESOLVED": 1,
                              "NO_STANDALONE_CONCERN": 2, "PARTIALLY_MAPPED": 0,
                              "CONTEXT_ONLY": 0},
}


class HumanDiagnosticTests(unittest.TestCase):
    def artifact_report(self, property_name):
        from artifacts import classify
        from unittest.mock import patch
        from validate import validate_repository

        data = fixture()
        path = "audit/findings/canonical/records/batch-001.json"
        data[path][property_name] = True
        data[path]["zzz"] = True
        artifacts = {name: load_json((json.dumps(value) + "\n").encode("utf-8"),
                                     classify(name))
                     for name, value in data.items()}
        with patch("validate.discover", return_value=sorted(artifacts)), \
                patch("validate.read_artifact",
                      side_effect=lambda root, name, category: artifacts[name]):
            code, report = validate_repository(ROOT)
        self.assertEqual(code, 1)
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(report["diagnostics"], sorted([
            {"code": "UNEXPECTED_FIELD", "path": path, "pointer": "/" + name,
             "message": "Unexpected envelope field"}
            for name in (property_name, "zzz")
        ] + [{"code": "TARGET_RESOLUTION",
              "path": "audit/findings/canonical/mappings/S01/batch-001.json",
              "pointer": "/coverage/0/edges/0/target",
              "message": "Target must resolve to exactly one valid canonical record"}],
            key=lambda item: (item["path"], item["pointer"])))
        return path, report

    def render(self, report, output_format):
        from contextlib import redirect_stdout
        from copy import deepcopy
        from io import BytesIO, TextIOWrapper
        from unittest.mock import patch
        from validate import main

        original = deepcopy(report)
        with BytesIO() as buffer:
            with TextIOWrapper(buffer, encoding="cp1252", newline="\n") as stream:
                with patch("validate.validate_repository", return_value=(1, report)), \
                        redirect_stdout(stream):
                    self.assertEqual(main(["--format", output_format]), 1)
                stream.flush()
                output = buffer.getvalue()
        self.assertEqual(report, original)
        return output

    def test_unicode_property_on_cp1252(self):
        path, report = self.artifact_report("\u2603")
        output = self.render(report, "human").decode("cp1252")
        self.assertTrue(output.startswith("Findings validation: FAIL (relationship integrity increment)\n"))
        self.assertTrue(output.endswith(
            f"UNEXPECTED_FIELD {path}#/zzz: Unexpected envelope field\n"
            f"UNEXPECTED_FIELD {path}#/\\u2603: Unexpected envelope field\n"))

    def test_control_characters_in_property(self):
        path, report = self.artifact_report("x\nPASS\x1b[2J")
        output = self.render(report, "human").decode("cp1252")
        self.assertNotIn("\x1b", output)
        self.assertNotIn("\nPASS", output)
        self.assertTrue(output.startswith("Findings validation: FAIL (relationship integrity increment)\n"))
        self.assertTrue(output.endswith(
            f"UNEXPECTED_FIELD {path}#/x\\nPASS\\u001b[2J: Unexpected envelope field\n"
            f"UNEXPECTED_FIELD {path}#/zzz: Unexpected envelope field\n"))

    def test_all_diagnostic_fields_are_escaped(self):
        from validate import new_report
        from validation import diagnostic

        report = new_report()
        report["status"] = "FAIL"
        report["diagnostics"] = [
            diagnostic("UNEXPECTED_FIELD", "path\n\u2603", "/x\t\\n",
                       "message\r\x1b[2J\x7f\u0085\u2028")
        ]
        output = self.render(report, "human")
        self.assertEqual(output.splitlines()[-1],
                         br"UNEXPECTED_FIELD path\n\u2603#/x\t\\n: message\r\u001b[2J\u007f\u0085\u2028")
        self.assertNotIn(b"\x1b", output)
        self.assertNotIn(b"\r", output)

    def test_json_round_trip(self):
        for property_name in ("\u2603", "x\nPASS\x1b[2J"):
            with self.subTest(property_name=property_name):
                _, report = self.artifact_report(property_name)
                output = self.render(report, "json")
                self.assertEqual(json.loads(output), report)
                self.assertNotIn(b"\x1b", output)
                self.assertEqual(len(output.splitlines()), 1)


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        for path, value in fixture().items():
            destination = self.root / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes((json.dumps(value) + "\n").encode("utf-8"))

    def run_cli(self, *args, default_root=False):
        command = [sys.executable, "-B", str(TOOL / "validate.py"), *args]
        if not default_root:
            command.extend(["--repo-root", str(self.root)])
        return subprocess.run(command, cwd=self.root, capture_output=True, text=True,
                              encoding="utf-8", timeout=30)

    def test_success_and_determinism(self):
        first = self.run_cli("--format", "json")
        second = self.run_cli("--format", "json")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(json.loads(first.stdout)["status"], "PASS")
        human = self.run_cli()
        self.assertEqual(human.returncode, 0)
        self.assertIn("PASS", human.stdout)

    def test_lexical_negative_zero(self):
        path = self.root / "audit/findings/canonical/mappings/S01/batch-001.json"
        original = path.read_bytes()
        for token in (b"0", b"-0", b"0.0", b"0e0", b"true", b"-1", b"00"):
            with self.subTest(token=token):
                path.write_bytes(original.replace(b'"accountIndex": 0',
                                                  b'"accountIndex": ' + token))
                result = self.run_cli("--format", "json")
                self.assertEqual(result.returncode, 0 if token == b"0" else 1)
                if token == b"-0":
                    self.assertIn("digits-only grammar", result.stdout)
        path.write_bytes(original.replace(b'"rationale": "reason"',
                                          b'"rationale": "text -0"'))
        self.assertEqual(self.run_cli().returncode, 0)

    def test_negative_zero_in_record_pair_and_selector(self):
        records = self.root / "audit/findings/canonical/records/batch-001.json"
        value = json.loads(records.read_bytes())
        value["records"][0]["links"] = [
            {"type": "SUPERSEDES", "target": "CAF-0002", "scope": "scope",
             "rationale": "reason", "evidence": ["ref"], "accounts": [{"later": 0, "earlier": 0}]}]
        records.write_bytes((json.dumps(value) + "\n").encode().replace(b'"later": 0', b'"later": -0'))
        result = self.run_cli("--format", "json")
        self.assertEqual(result.returncode, 1)
        self.assertIn("digits-only grammar", result.stdout)
        records.write_bytes((json.dumps(list(fixture().values())[1]) + "\n").encode())
        mappings = self.root / "audit/findings/canonical/mappings/S01/batch-001.json"
        value = json.loads(mappings.read_bytes())
        value["coverage"][0]["edges"][0]["selector"] = {"type": "PART", "index": 0}
        mappings.write_bytes((json.dumps(value) + "\n").encode().replace(b'"index": 0', b'"index": -0'))
        result = self.run_cli("--format", "json")
        self.assertEqual(result.returncode, 1)
        self.assertIn("digits-only grammar", result.stdout)

    def test_historical_negative_zero_compatibility(self):
        for category in ("raw", "pilot"):
            self.assertEqual(load_json(b'{"value":-0}\n', category), {"value": 0})

    def test_dataset_error(self):
        path = self.root / "audit/findings/canonical/records/batch-001.json"
        path.write_bytes(b'{"x":1,"x":2}\n')
        result = self.run_cli("--format", "json")
        self.assertEqual(result.returncode, 1)
        self.assertIn("INVALID_JSON", [item["code"] for item in json.loads(result.stdout)["diagnostics"]])

    def test_misplaced_json(self):
        path = self.root / "audit/findings/canonical/unknown.json"
        path.write_bytes(b'{}\n')
        result = self.run_cli("--format", "json")
        self.assertEqual(result.returncode, 1)
        self.assertIn("UNSUPPORTED_ARTIFACT", result.stdout)

    def test_missing_required_input(self):
        (self.root / "audit/findings/raw/S01/batch-001.json").unlink()
        result = self.run_cli("--format", "json")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "ERROR")

    def test_json_invocation_error(self):
        result = self.run_cli("--format", "json", "--invalid-option")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "ERROR")

    def test_invocation_error(self):
        result = self.run_cli("--invalid-option")
        self.assertEqual(result.returncode, 2)

    def test_repository_fixture_from_other_directory(self):
        result = self.run_cli("--format", "json", default_root=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        summary = json.loads(result.stdout)["population"]
        for name, expected in EXPECTED.items():
            with self.subTest(name=name):
                self.assertEqual(summary[name], expected)



class AdditionalIntegrityTests(unittest.TestCase):
    def test_raw_and_canonical_envelope_keys(self):
        from validation import validate_artifacts
        data = fixture()
        data["audit/findings/raw/S01/batch-001.json"]["records"] = []
        data["audit/findings/canonical/records/batch-001.json"]["extra"] = True
        diagnostics, _ = validate_artifacts(data)
        self.assertEqual(sum(item["code"] == "UNEXPECTED_FIELD" for item in diagnostics), 2)

    def test_mapping_group(self):
        from validation import validate_artifacts
        data = fixture()
        path = "audit/findings/canonical/mappings/S01/batch-001.json"
        data[path.replace("S01", "S02")] = data.pop(path)
        diagnostics, _ = validate_artifacts(data)
        self.assertIn("SOURCE_GROUP_MISMATCH", [item["code"] for item in diagnostics])

    def test_amendment_envelope(self):
        from validation import validate_artifacts
        data = fixture()
        path = "audit/findings/canonical/amendments/change-001.json"
        data[path] = canonical_batch("amendment", {})
        diagnostics, counts = validate_artifacts(data)
        self.assertEqual(diagnostics, [])
        self.assertEqual(counts["authoritative_amendment_files"], 1)
        data[path]["amendment"] = []
        self.assertIn("FIELD_TYPE", [item["code"] for item in validate_artifacts(data)[0]])

    def test_numeric_alias_duplicate(self):
        from validation import validate_artifacts
        data = fixture()
        batch = data["audit/findings/raw/S01/batch-001.json"]
        batch["occurrences"].append({"rawId": "RAW-S01-0001",
                                     "sourceReferences": [{"sourceId": "S01"}]})
        batch["recordCount"] = 2
        codes = [item["code"] for item in validate_artifacts(data)[0]]
        self.assertIn("DUPLICATE_RAW_SEQUENCE", codes)
        self.assertIn("RAW_ID_FORMAT", codes)

    def test_non_object_entries_and_edge(self):
        from validation import validate_artifacts
        data = fixture()
        data["audit/findings/raw/S01/batch-001.json"]["occurrences"] = [None]
        data["audit/findings/canonical/records/batch-001.json"]["records"] = [True]
        data["audit/findings/canonical/mappings/S01/batch-001.json"]["coverage"][0]["edges"] = [0]
        diagnostics, _ = validate_artifacts(data)
        self.assertEqual(sum(item["code"] == "FIELD_TYPE" for item in diagnostics), 3)

    def test_unreadable_artifact(self):
        from unittest.mock import patch
        from artifacts import InputError, read_artifact
        from validate import validate_repository
        with patch.object(Path, "read_bytes", side_effect=PermissionError):
            with self.assertRaises(InputError):
                read_artifact(ROOT, "audit/findings/raw/S01/batch-001.json", "raw")
            code, report = validate_repository(ROOT)
            self.assertEqual(code, 2)
            self.assertEqual(report["diagnostics"][0]["code"], "INPUT_ACCESS")
