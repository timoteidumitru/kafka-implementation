"""Historical preservation tests using disposable repositories."""
import contextlib
import errno
import hashlib
import io
import json
from pathlib import Path
import subprocess
import stat
import tempfile
import unittest
from unittest.mock import patch

from test_validation import ROOT, fixture

from validate import main


class ActivationTests(unittest.TestCase):
    def test_standard_and_unavailable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for path, value in fixture().items():
                destination = root / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes((json.dumps(value) + "\n").encode())
            for requested, expected_code, expected_state in (
                (False, 0, "NOT_RUN"), (True, 2, "ERROR")
            ):
                with self.subTest(requested=requested), contextlib.redirect_stdout(io.StringIO()) as output:
                    args = ["--repo-root", directory, "--format", "json"]
                    if requested:
                        args.append("--verify-history")
                    code = main(args)
                    self.assertEqual(code, expected_code)
                    self.assertEqual(json.loads(output.getvalue()).get("historical_verification", {}).get("status"),
                                     expected_state)

    def test_requested_flag_is_recognised(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            main(["--verify-history", "--format", "json", "--repo-root", str(ROOT)])
        report = json.loads(output.getvalue())
        self.assertTrue(report.get("historical_verification", {}).get("requested"))
        self.assertNotIn("INVOCATION_ERROR", [item["code"] for item in report["diagnostics"]])

class HistoricalTests(unittest.TestCase):
    def setUp(self):
        from historical import CHECKSUMS, EVIDENCE, MANIFEST, SCHEMA, SOURCE_INVENTORY
        self.checksums = CHECKSUMS
        self.evidence = EVIDENCE + "/report.txt"
        self.manifest = MANIFEST
        self.schema = SCHEMA
        self.source = "audit/original & source.md"
        self.raw = "audit/findings/raw/S01/batch-001.json"
        self.temporary = tempfile.TemporaryDirectory(prefix="historical fixture ")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.git("init", "-q")
        self.git("config", "core.autocrlf", "false")
        self.write(".gitattributes", b"audit/findings/evidence/** -text\n")
        self.write(self.source, b"Original source\nSecond line\n")
        self.write(self.schema, b"Original schema\n")
        self.write(self.evidence, b"Original evidence\n")
        digest = hashlib.sha256(self.read(self.evidence)).hexdigest()
        self.write(self.checksums, (digest + "  report.txt\n").encode())
        self.write(SOURCE_INVENTORY,
                   f"| S01 | Original source - `{self.source}` | Complete | Context |\n".encode())
        for path, data in fixture().items():
            if path == self.raw:
                data.update(originalReportReference=self.evidence, originalReportSha256=digest)
            self.write(path, (json.dumps(data) + "\n").encode())
        self.save()
        self.commit = self.git("rev-parse", "HEAD").strip()
        self.tree = self.git("rev-parse", "HEAD^{tree}").strip()
        self.declaration = (f"# Manifest\n\n## Input and historical C1 boundary\n\n"
                            f"at PR #16 merge {self.commit},\ntree {self.tree}.\n").encode()
        self.write(self.manifest, self.declaration)
        self.save()

    def git(self, *args):
        result = subprocess.run(["git", "--no-optional-locks", "-C", str(self.root), *args],
                                capture_output=True, check=True, timeout=30)
        return result.stdout.decode("utf-8")

    def save(self):
        self.git("add", "-A")
        self.git("-c", "user.name=Historical fixture", "-c",
                 "user.email=fixture@example.invalid", "commit", "-qm", "fixture")

    def write(self, path, data):
        destination = self.root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)

    def read(self, path):
        return (self.root / path).read_bytes()

    def verify(self, commit=None, tree=None):
        from historical import verify_history
        return verify_history(self.root, commit or self.commit, tree or self.tree)

    def assert_issue(self, code, path, surface=None, state="FAILED"):
        actual, diagnostics, _ = self.verify()
        self.assertEqual(actual, state, diagnostics)
        self.assertTrue(any(item["code"] == code and item["path"] == path
                            and (surface is None or item["message"].startswith(surface))
                            for item in diagnostics), diagnostics)

    def test_clean_lf_and_read_only(self):
        def snapshot():
            return {path.relative_to(self.root).as_posix(): path.read_bytes()
                    for path in self.root.rglob("*")
                    if path.is_file() and ".git" not in path.relative_to(self.root).parts}
        before = self.git("status", "--porcelain=v1")
        original = snapshot()
        index = self.read(".git/index")
        head = self.git("rev-parse", "HEAD")
        self.assertEqual(self.verify(), ("VERIFIED", [], {
            "original_sources": 1, "raw_batches": 1, "evidence_artifacts": 2,
            "governed_inputs": 5}))
        self.assertEqual(self.git("status", "--porcelain=v1"), before)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(snapshot(), original)
        self.assertEqual(self.read(".git/index"), index)

    def test_missing_governed_inputs(self):
        for path in (self.raw, self.source, self.evidence, self.schema):
            with self.subTest(path=path):
                original = self.read(path)
                (self.root / path).unlink()
                self.assert_issue("HISTORY_MISSING", path, "Working copy")
                if path == self.evidence:
                    self.assertFalse(any(issue["code"] in ("HISTORY_CHECKSUM", "HISTORY_REPORT_DIGEST")
                                         for issue in self.verify()[1]))
                self.write(path, original)

    def test_unexpected_inputs(self):
        for path in ("audit/findings/raw/S01/batch-002.json",
                     "audit/findings/evidence/extra.txt"):
            with self.subTest(path=path):
                self.write(path, b"extra\n")
                self.assert_issue("HISTORY_UNEXPECTED", path, "Working copy")
                self.save()
                (self.root / path).unlink()
                self.assert_issue("HISTORY_UNEXPECTED", path, "HEAD")
                self.save()

    def verify_committed_inventory(self, transform):
        from historical import LocalGit
        original = LocalGit.inventory

        def inventory(git, revision):
            entries = original(git, revision)
            return entries if revision == self.tree else transform(entries)

        with patch.object(LocalGit, "inventory", inventory):
            return self.verify()

    def test_committed_case_aliases(self):
        aliases = ("audit/findings/RAW/extra.txt",
                   "AUDIT/Findings/EVIDENCE/extra.txt",
                   self.raw.replace("/raw/", "/RAW/"),
                   self.evidence.replace("/evidence/", "/EVIDENCE/"),
                   self.schema.upper(), self.source.upper())
        for alias in aliases:
            with self.subTest(alias=alias):
                state, diagnostics, _ = self.verify_committed_inventory(
                    lambda entries: dict(entries, **{alias: entries[self.raw]}))
                self.assertEqual(state, "FAILED", diagnostics)
                self.assertTrue(any(item["code"] == "HISTORY_UNEXPECTED"
                                    and item["path"] == alias
                                    and item["message"].startswith("HEAD:")
                                    for item in diagnostics), diagnostics)

    def test_committed_case_alias_replacement(self):
        alias = self.raw.replace("/raw/", "/RAW/")

        def replace(entries):
            entries[alias] = entries.pop(self.raw)
            return entries

        state, diagnostics, _ = self.verify_committed_inventory(replace)
        self.assertEqual(state, "FAILED", diagnostics)
        self.assertEqual({(item["code"], item["path"]) for item in diagnostics},
                         {("HISTORY_MISSING", self.raw), ("HISTORY_UNEXPECTED", alias)})

    def test_committed_case_scope_and_order(self):
        outside = ("audit/findings/RAW-backup/extra.txt", "audit/findings/EVIDENCE2/extra.txt")
        aliases = ("audit/findings/RAW/z.txt", "AUDIT/findings/EVIDENCE/a.txt")

        def add(entries, paths):
            return dict(entries, **{path: entries[self.raw] for path in paths})

        self.assertEqual(self.verify_committed_inventory(lambda entries: add(entries, outside))[0:2],
                         ("VERIFIED", []))
        first = self.verify_committed_inventory(lambda entries: add(entries, outside + aliases))
        second = self.verify_committed_inventory(
            lambda entries: dict(reversed(list(add(entries, outside + aliases).items()))))
        self.assertEqual(first, second)
        self.assertEqual(first[0], "FAILED", first[1])
        self.assertEqual({item["path"] for item in first[1]}, set(aliases))

    def test_raw_narrative(self):
        self.write(self.raw, self.read(self.raw).replace(b'"coverage": "test"',
                                                         b'"coverage": "edited"'))
        self.assert_issue("HISTORY_CONTENT", self.raw, "Working copy")

    def test_evidence_modified_and_committed_repair(self):
        original = self.read(self.evidence)
        self.write(self.evidence, b"Changed evidence\n")
        self.assert_issue("HISTORY_CONTENT", self.evidence, "Working copy")
        self.assert_issue("HISTORY_CHECKSUM", self.evidence, "Working copy")
        self.assert_issue("HISTORY_REPORT_DIGEST", self.raw, "Working copy")
        self.save()
        self.write(self.evidence, original)
        self.assert_issue("HISTORY_CONTENT", self.evidence, "HEAD")

    def test_missing_committed_input_repaired(self):
        original = self.read(self.source)
        (self.root / self.source).unlink()
        self.save()
        self.write(self.source, original)
        self.assert_issue("HISTORY_MISSING", self.source, "HEAD")

    def test_checksum_list_change(self):
        self.write(self.checksums, b"")
        self.assert_issue("HISTORY_CHECKSUM", self.checksums)
        self.write(self.checksums, b"0" * 64 + b"  report.txt\n")
        self.assert_issue("HISTORY_CHECKSUM", self.checksums)

    def test_coordinated_digest_change(self):
        content = b"Rewritten evidence\n"
        digest = hashlib.sha256(content).hexdigest()
        self.write(self.evidence, content)
        self.write(self.checksums, (digest + "  report.txt\n").encode())
        batch = json.loads(self.read(self.raw))
        batch["originalReportSha256"] = digest
        self.write(self.raw, (json.dumps(batch) + "\n").encode())
        self.assert_issue("HISTORY_CONTENT", self.evidence)
        self.assert_issue("HISTORY_CHECKSUM", self.checksums)
        self.assert_issue("HISTORY_REPORT_DIGEST", self.raw)

    def test_pin_declarations(self):
        for value in (b"", self.declaration.replace(self.commit.encode(), b"0" * 40),
                      self.declaration.replace(self.tree.encode(), b"1" * 40),
                      self.declaration.replace(b"merge ", b"merge invalid"),
                      self.declaration * 2, self.declaration + b"\nat PR #17 merge "
                      + b"0" * 40 + b", tree " + b"1" * 40 + b".\n",
                      self.declaration + b"\nat PR #16 merge "
                      + b"0" * 40 + b",\ntree " + b"1" * 40 + b".\n"):
            with self.subTest(value=value):
                self.write(self.manifest, value)
                self.assert_issue("HISTORY_PIN", self.manifest, "Working copy")
        self.save()
        self.write(self.manifest, self.declaration)
        self.assert_issue("HISTORY_PIN", self.manifest, "HEAD")

    def test_authority_inactive_or_competing(self):
        heading, authority = self.declaration.split(b"\n\n", 2)[1:]
        prefix = b"# Manifest\n\n" + heading + b"\n\n"
        conflict = b"Input commit: " + b"0" * 40 + b"\nInput tree: " + b"1" * 40 + b"\n"
        competing_authority = authority.replace(self.commit.encode(), b"0" * 40)
        for label, body in (
            ("comment", b"<!--\n" + authority + b"-->\n"),
            ("fence", b"```markdown\n" + authority + b"```\n"),
            ("tilde fence", b"~~~\n" + authority + b"~~~\n"),
            ("PR before", competing_authority + authority),
            ("PR after", authority + competing_authority),
            ("before", conflict + authority),
            ("after", authority + conflict),
            ("inline tree", authority + b"Alternative tree " + b"1" * 40 + b".\n"),
            ("malformed input", authority + b"Input commit invalid\n"),
            ("duplicate", authority + authority),
        ):
            with self.subTest(label=label):
                self.write(self.manifest, prefix + body)
                self.assert_issue("HISTORY_PIN", self.manifest, "Working copy")

    def test_authority_later_checkpoints(self):
        authority = self.declaration.split(b"\n\n", 2)[2]
        for reference in (authority, authority.replace(self.commit.encode(), b"0" * 40)
                             .replace(self.tree.encode(), b"1" * 40)):
            with self.subTest(reference=reference):
                self.write(self.manifest, self.declaration + b"\n## Later checkpoint\n\n" + reference)
                self.save()
                self.assertEqual(self.verify()[0:2], ("VERIFIED", []))

    def test_authority_inactive_examples_and_headings_ignored(self):
        example = b"## Input and historical C1 boundary\n" + self.declaration.split(b"\n\n", 2)[2]
        prefix, authority = self.declaration.split(b"\n\n", 2)[1:]
        for inactive in (b"<!--\n" + example + b"-->\n", b"````markdown\n```\n" + example + b"````\n"):
            with self.subTest(inactive=inactive):
                self.write(self.manifest, b"# Manifest\n\n" + prefix + b"\n\n" + inactive + authority)
                self.save()
                self.assertEqual(self.verify()[0:2], ("VERIFIED", []))

    def test_authority_invalid_committed_surface(self):
        inactive = self.declaration.replace(b"at PR", b"<!--\nat PR") + b"-->\n"
        self.write(self.manifest, inactive)
        self.save()
        self.write(self.manifest, self.declaration)
        self.assert_issue("HISTORY_PIN", self.manifest, "HEAD")
        self.save()
        self.write(self.manifest, inactive)
        self.assert_issue("HISTORY_PIN", self.manifest, "Working copy")

    def test_equivalent_authority_single_heading(self):
        heading, authority = self.declaration.split(b"\n\n", 2)[1:]
        for equivalent in (heading + b" ##", heading + b" #",
                           b"   " + heading + b"\t####\t",
                           heading.replace(b"## ", b"##\t"), heading.replace(b"## ", b"##  ")):
            with self.subTest(heading=equivalent):
                self.write(self.manifest, b"# Manifest\n\n" + equivalent + b"\n\n" + authority)
                self.save()
                self.assertEqual(self.verify()[0:2], ("VERIFIED", []))

    def test_equivalent_authority_conflicting_duplicate(self):
        heading, authority = self.declaration.split(b"\n\n", 2)[1:]
        conflict = authority.replace(self.commit.encode(), b"0" * 40)
        self.write(self.manifest, self.declaration + b"\n" + heading + b" ##\n\n" + conflict)
        self.save()
        self.assert_issue("HISTORY_PIN", self.manifest, "HEAD")
        self.assert_issue("HISTORY_PIN", self.manifest, "Working copy")

    def test_equivalent_authority_conflicting_duplicate_reverse(self):
        heading, authority = self.declaration.split(b"\n\n", 2)[1:]
        conflict = authority.replace(self.commit.encode(), b"0" * 40)
        self.write(self.manifest, heading + b" ##\n\n" + conflict + b"\n" + self.declaration)
        self.save()
        self.assert_issue("HISTORY_PIN", self.manifest, "HEAD")
        self.assert_issue("HISTORY_PIN", self.manifest, "Working copy")

    def test_equivalent_authority_identical_duplicate(self):
        heading, authority = self.declaration.split(b"\n\n", 2)[1:]
        for equivalent in (heading + b" ##", heading + b"\t#",
                           heading.replace(b"## ", b"##\t")):
            with self.subTest(heading=equivalent):
                self.write(self.manifest, self.declaration + b"\n" + equivalent + b"\n\n" + authority)
                self.assert_issue("HISTORY_PIN", self.manifest, "Working copy")

    def test_equivalent_authority_duplicate_surfaces(self):
        heading, authority = self.declaration.split(b"\n\n", 2)[1:]
        duplicate = self.declaration + b"\n" + heading + b" ##\n\n" + authority
        self.write(self.manifest, duplicate)
        self.save()
        self.write(self.manifest, self.declaration)
        with self.subTest(surface="HEAD"):
            self.assert_issue("HISTORY_PIN", self.manifest, "HEAD")
            self.assertFalse(any(item["message"].startswith("Working copy:")
                                 for item in self.verify()[1]))
        self.save()
        self.write(self.manifest, duplicate)
        with self.subTest(surface="Working copy"):
            self.assert_issue("HISTORY_PIN", self.manifest, "Working copy")
            self.assertFalse(any(item["message"].startswith("HEAD:")
                                 for item in self.verify()[1]))

    def test_equivalent_authority_later_checkpoints(self):
        heading, authority = self.declaration.split(b"\n\n", 2)[1:]
        conflict = authority.replace(self.commit.encode(), b"0" * 40).replace(self.tree.encode(), b"1" * 40)
        for later in (b"## Later checkpoint ##", b"   ##\tLater checkpoint #\t",
                      heading + b"##", heading + b" \\##", heading + b" ## suffix",
                      b"##"):
            for reference in (authority, conflict):
                with self.subTest(heading=later, reference=reference):
                    self.write(self.manifest, self.declaration + b"\n" + later + b"\n\n" + reference)
                    self.save()
                    self.assertEqual(self.verify()[0:2], ("VERIFIED", []))

    def test_equivalent_authority_inactive_examples(self):
        heading, authority = self.declaration.split(b"\n\n", 2)[1:]
        example = heading + b" ##\n\n" + authority.replace(self.commit.encode(), b"0" * 40)
        for inactive in (b"<!--\n" + example + b"-->\n",
                         b"\x60\x60\x60markdown\n" + example + b"\x60\x60\x60\n",
                         b"~~~\n" + example + b"~~~\n"):
            with self.subTest(inactive=inactive):
                self.write(self.manifest, b"# Manifest\n\n" + heading + b"\n\n" + inactive + authority)
                self.save()
                self.assertEqual(self.verify()[0:2], ("VERIFIED", []))

    def test_missing_pin_manifest(self):
        (self.root / self.manifest).unlink()
        self.assert_issue("HISTORY_PIN", self.manifest)

    def test_unavailable_authority(self):
        for commit, tree in (("0" * 40, self.tree), (self.commit, "0" * 40),
                             (self.tree, self.tree),
                             (self.commit, self.git("rev-parse", "HEAD^{tree}").strip())):
            with self.subTest(commit=commit, tree=tree):
                state, issues, _ = self.verify(commit, tree)
                self.assertEqual(state, "ERROR")
                self.assertIn("HISTORY_UNAVAILABLE", [item["code"] for item in issues])

    def test_git_unavailable_and_nonroot(self):
        from historical import verify_history
        with patch("historical.subprocess.run", side_effect=FileNotFoundError):
            self.assertEqual(self.verify()[0], "ERROR")
        self.assertEqual(verify_history(self.root / "audit", self.commit, self.tree)[0], "ERROR")

    def test_committed_crlf_is_not_checkout_conversion(self):
        self.write(self.source, self.read(self.source).replace(b"\n", b"\r\n"))
        self.save()
        self.assert_issue("HISTORY_CONTENT", self.source, "HEAD")

    def test_permitted_crlf_and_mixed_text(self):
        for path in (self.raw, self.schema, self.source):
            original = self.read(path)
            self.write(path, original.replace(b"\n", b"\r\n"))
        self.assertEqual(self.verify()[0], "VERIFIED")
        for modified in (b"Original source\r\nSecond line\n",
                         b"\xef\xbb\xbfOriginal source\nSecond line\n",
                         b"Original source \r\nSecond line\r\n"):
            self.write(self.source, modified)
            self.assert_issue("HISTORY_CONTENT", self.source)

    def test_evidence_crlf_rejected(self):
        self.write(self.evidence, self.read(self.evidence).replace(b"\n", b"\r\n"))
        self.assert_issue("HISTORY_CONTENT", self.evidence)

    def test_canonical_growth_ignored(self):
        from validate import validate_repository
        records_path = "audit/findings/canonical/records/batch-001.json"
        mappings_path = "audit/findings/canonical/mappings/S01/batch-001.json"
        records = json.loads(self.read(records_path))
        records["records"][0]["id"] = "CAF-10001"
        self.write(records_path.replace("001.json", "002.json"),
                   (json.dumps(records) + "\n").encode())
        mappings = json.loads(self.read(mappings_path))
        entry = mappings["coverage"][0]
        entry["edges"].append(dict(entry["edges"][0], target="CAF-10001"))
        self.write(mappings_path, (json.dumps(mappings) + "\n").encode())
        self.save()
        self.assertEqual(self.verify()[0], "VERIFIED")
        code, report = validate_repository(self.root)
        self.assertEqual(code, 0, report["diagnostics"])
        self.assertEqual(report["population"]["canonical_identities"], 2)

    def test_unsafe_report_references(self):
        batch = json.loads(self.read(self.raw))
        for path in ("../outside.txt", "C:/outside.txt", "/outside.txt",
                     "audit/findings/evidence/../raw/file.txt", "audit\\outside.txt"):
            with self.subTest(path=path):
                batch["originalReportReference"] = path
                self.write(self.raw, (json.dumps(batch) + "\n").encode())
                self.assert_issue("HISTORY_REPORT_DIGEST", self.raw)

    def test_nonregular_file(self):
        (self.root / self.evidence).unlink()
        (self.root / self.evidence).mkdir()
        self.assert_issue("HISTORY_UNSAFE_PATH", self.evidence)

    def test_symlink(self):
        (self.root / self.evidence).unlink()
        try:
            (self.root / self.evidence).symlink_to(self.root / self.source)
        except OSError as error:
            if getattr(error, "winerror", None) == 1314 or error.errno in (errno.EPERM, errno.EACCES, errno.ENOSYS):
                self.skipTest(f"Symbolic links unavailable (errno {error.errno}, winerror {getattr(error, 'winerror', None)})")
            raise
        self.assert_issue("HISTORY_UNSAFE_PATH", self.evidence)

    def test_unavailable_head_preserves_working_copy_violation(self):
        from historical import LocalGit, HistoryUnavailable
        original = LocalGit.run
        self.write(self.source, b"edited\n")

        def unavailable_head(git, *args):
            if args == ("rev-parse", "--verify", "HEAD^{commit}"):
                raise HistoryUnavailable("HEAD unavailable")
            return original(git, *args)

        with patch.object(LocalGit, "run", unavailable_head):
            self.assert_issue("HISTORY_UNAVAILABLE", "", "HEAD", state="ERROR")
            self.assert_issue("HISTORY_CONTENT", self.source, "Working copy", state="ERROR")

    def test_deterministic_diagnostics(self):
        self.write("audit/findings/evidence/z.txt", b"z")
        self.write("audit/findings/evidence/a.txt", b"a")
        first = self.verify()
        original = Path.iterdir
        with patch.object(Path, "iterdir", lambda path: iter(reversed(list(original(path))))):
            self.assertEqual(self.verify(), first)

    def test_cli_report_states(self):
        from historical import COMMIT, TREE
        self.assertNotEqual(COMMIT, self.commit)
        self.assertNotEqual(TREE, self.tree)
        with patch("historical.COMMIT", self.commit), patch("historical.TREE", self.tree):
            for state, expected_code in (("NOT_RUN", 0), ("VERIFIED", 0),
                                         ("FAILED", 1), ("ERROR", 2)):
                if state == "FAILED":
                    self.write(self.source, b"modified\n")
                if state == "ERROR":
                    (self.root / self.evidence).unlink()
                    (self.root / self.evidence).mkdir()
                    # An unavailable authority alongside an input alteration.
                    pin = patch("historical.COMMIT", "0" * 40)
                else:
                    pin = contextlib.nullcontext()
                with pin:
                    for output_format in ("human", "json"):
                        args = ["--repo-root", str(self.root), "--format", output_format]
                        if state != "NOT_RUN":
                            args.append("--verify-history")
                        with contextlib.redirect_stdout(io.StringIO()) as output:
                            code = main(args)
                        self.assertEqual(code, expected_code, output.getvalue())
                        if output_format == "json":
                            self.assertEqual(json.loads(output.getvalue())["historical_verification"]["status"], state)
                        else:
                            self.assertIn("Historical preservation: " + state, output.getvalue())


class AcceptedHistoryTests(unittest.TestCase):
    def test_accepted_pr16_dataset(self):
        from historical import verify_history, COMMIT
        from validate import validate_repository
        state, diagnostics, pop = verify_history(ROOT)
        self.assertEqual(state, "VERIFIED", diagnostics)
        self.assertEqual(pop, {"original_sources": 12, "raw_batches": 12,
                               "evidence_artifacts": 15, "governed_inputs": 40})
        code, report = validate_repository(ROOT, True)
        self.assertEqual(code, 0, report["diagnostics"])
        self.assertEqual(report["population"]["historical_raw_occurrences"], 1669)
        self.assertEqual(report["population"]["unique_raw_ids"], 1669)
        # PR #16 superseded the PR #15 S02 fingerprint.
        from historical import LocalGit
        result = LocalGit(ROOT).run("show", COMMIT + ":audit/findings/raw/S02/batch-001.json")
        self.assertEqual(hashlib.sha256(result).hexdigest(),
                         "34b57b542351f42d6722abfffb35739d7009eb6f66128d7e1fbeae5f34fcfad7")


class HistoricalParsingTests(unittest.TestCase):
    def test_inventory_order_and_ambiguity(self):
        from historical import source_paths
        first = b"| S01 | Source - `audit/a.md` | Complete | Context |"
        second = b"| S02 | Source - `audit/b.md` | Complete | Context |"
        self.assertEqual(source_paths(first + b"\n" + second),
                         source_paths(second + b"\n" + first))
        for invalid in (first + b"\n" + first,
                        first + b"\n" + second.replace(b"audit/b.md", b"AUDIT/A.md"),
                        first.replace(b"audit/a.md", b"../outside.md"),
                        first.replace(b"audit/a.md", b"C:/outside.md"),
                        first.replace(b"audit/a.md", b"audit/a.md` and `audit/b.md")):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                source_paths(invalid)

    def test_intermediate_reparse_point_is_not_followed(self):
        from historical import checked_path, UnsafePath
        from types import SimpleNamespace
        root = Path("fixture")
        redirect = SimpleNamespace(st_mode=stat.S_IFDIR,
                                   st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
        with patch.object(Path, "lstat", return_value=redirect) as lstat:
            with self.assertRaises(UnsafePath):
                checked_path(root, "audit/findings/evidence/report.txt")
            lstat.assert_called_once()

    def test_checksum_path_safety(self):
        from historical import checksum_entries, EVIDENCE
        evidence = {EVIDENCE + "/report.txt"}
        for path in (b"../outside.txt", b"/outside.txt", b"C:/outside.txt",
                     b"folder/report.txt", b"report.txt:stream", b"report.txt "):
            with self.subTest(path=path), self.assertRaises(ValueError):
                checksum_entries(b"0" * 64 + b"  " + path + b"\n", evidence)
