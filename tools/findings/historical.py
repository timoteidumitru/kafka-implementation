"""Read-only preservation of the accepted PR #16 historical dataset."""
from decimal import InvalidOperation
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess

from artifacts import is_redirect, load_json
from validation import diagnostic, sorted_diagnostics

COMMIT = "e3a585c1967e5a41f3faca80c8f178e0b8f8045f"
TREE = "1b99040dba5856340c606da1a81346796da997a6"
PREFIX = "audit/findings/"
RAW = PREFIX + "raw"
EVIDENCE = PREFIX + "evidence"
SOURCE_INVENTORY = PREFIX + "SOURCE_INVENTORY.md"
SCHEMA = PREFIX + "FINDINGS_SCHEMA.md"
CHECKSUMS = EVIDENCE + "/SHA256SUMS.txt"
MANIFEST = PREFIX + "canonical/CONSOLIDATION_MANIFEST.md"
SHA256 = re.compile(r"[0-9a-fA-F]{64}")
REGULAR_MODES = {"100644", "100755"}
RESERVED_NAME = re.compile(r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9\u00b9\u00b2\u00b3]|LPT[1-9\u00b9\u00b2\u00b3])", re.IGNORECASE)


class HistoryUnavailable(Exception):
    """Required Git or filesystem content is unavailable."""


class UnsafePath(ValueError):
    """A path cannot be accessed safely."""


def safe_path(path):
    if not isinstance(path, str) or not path:
        raise UnsafePath()
    for part in path.split("/"):
        if (not part or re.search(r'[<>:"\\|?*\x00-\x1f\x7f]', part)
                or part in (".", "..") or part.endswith((" ", "."))
                or RESERVED_NAME.fullmatch(part.split(".", 1)[0].rstrip(" "))):
            raise UnsafePath()
    return path


def governed(path):
    return any(path.casefold().startswith(directory.casefold() + "/")
               for directory in (RAW, EVIDENCE))


class LocalGit:
    def __init__(self, root):
        self.root = root.resolve(strict=True)
        top = self.run("rev-parse", "--show-toplevel").decode("utf-8").rstrip("\r\n")
        if Path(top).resolve(strict=True) != self.root:
            raise HistoryUnavailable("Repository root is not the Git worktree root")

    def run(self, *args):
        env = os.environ.copy()
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                     "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                     "GIT_NAMESPACE", "GIT_PREFIX"):
            env.pop(name, None)
        env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1",
                   GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="")
        try:
            return subprocess.run(
                ["git", "--no-replace-objects", "-C", str(self.root), *args],
                env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                check=True, timeout=60).stdout
        except (OSError, subprocess.SubprocessError) as error:
            raise HistoryUnavailable("Required local Git command failed") from error

    def authority(self, commit, tree):
        if self.run("cat-file", "-t", commit) != b"commit\n":
            raise HistoryUnavailable("Historical authority is not a commit")
        if self.run("cat-file", "-t", tree) != b"tree\n":
            raise HistoryUnavailable("Historical authority tree is unavailable")
        if self.run("cat-file", "commit", commit).split(b"\n", 1)[0] != b"tree " + tree.encode():
            raise HistoryUnavailable("Historical commit does not reference the approved tree")

    def inventory(self, revision):
        result = {}
        for entry in self.run("ls-tree", "-r", "-t", "-z", revision).split(b"\0"):
            if entry:
                metadata, path = entry.split(b"\t", 1)
                mode, _, object_id = metadata.decode("ascii").split()
                result[path.decode("utf-8", errors="surrogateescape")] = (mode, object_id)
        return result

    def blob(self, entry):
        mode, object_id = entry
        if mode not in REGULAR_MODES:
            raise UnsafePath()
        return self.run("cat-file", "blob", object_id)


def source_paths(data):
    """Read only the primary inventory table, excluding supporting references."""
    rows = []
    for line in data.decode("utf-8").splitlines():
        if not re.match(r"^\|\s*S[0-9]+\s*\|", line):
            continue
        match = re.fullmatch(r"\|\s*(S[0-9]+)\s*\|[^|`]*`([^`]+)`\s*\|[^|]+\|[^|]+\|", line)
        if not match:
            raise ValueError("Malformed primary source inventory row")
        rows.append((match[1], safe_path(match[2])))
    if (not rows or len({group for group, _ in rows}) != len(rows)
            or len({path.casefold() for _, path in rows}) != len(rows)):
        raise ValueError("Missing or ambiguous primary source inventory")
    return {path for _, path in rows}


def active_manifest_lines(text):
    """Yield active lines of the manifest's ATX sections, ignoring examples."""
    comment = False
    fence = None
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + re.escape(fence[0]) +
                            r"{" + str(len(fence)) + r",}[ \t]*", line):
                fence = None
            yield ""
            continue
        if not comment:
            opening = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
            if opening:
                fence = opening[1]
                yield ""
                continue
        active = []
        while line:
            delimiter = "-->" if comment else "<!--"
            before, found, line = line.partition(delimiter)
            if not comment:
                active.append(before)
            if found:
                comment = not comment
                active.append(" ")
        yield "".join(active)


def pin_matches(data, commit, tree):
    try:
        text = "\n".join(active_manifest_lines(data.decode("utf-8")))
    except UnicodeError:
        return False
    # Later checkpoints can cite any revision; only the input section declares authority.
    headings = []
    for match in re.finditer(r"(?m)^ {0,3}(#{1,6})(?=[ \t]|$)([^\n]*)$", text):
        # Closing hashes require preceding whitespace and must end the heading.
        title = re.sub(r"[ \t]+#+[ \t]*$", "", match[2]).strip(" \t")
        headings.append((match.start(), match.end(), len(match[1]), title))
    authorities = [heading for heading in headings
                   if heading[2:] == (2, "Input and historical C1 boundary")]
    if len(authorities) != 1:
        return False
    _, start, _, _ = authorities[0]
    end = next((position for position, _, level, _ in headings
                if position > start and level <= 2), len(text))
    section = text[start:end]
    declarations = re.findall(
        r"(?m)^ {0,3}at PR #16 merge ([0-9a-f]{40}),[ \t]*\n?"
        r"[ \t]*tree ([0-9a-f]{40})\.[ \t]*$", section)
    # Explicit commit/tree declarations and PR merge clauses must be unique,
    # including competing inline values or labelled input declarations.
    revision_fields = re.findall(
        r"(?i)\b(?:input[ \t]+(?:commit|tree)\b|(?:commit|tree)\b"
        r"(?:[ \t]*[:=]|[ \t]+`?[0-9a-f]{7,}\b))", section)
    return (declarations == [(commit, tree)]
            and len(re.findall(r"(?i)\bPR\s*#[0-9]+\s+merge\b", section)) == 1
            and len(revision_fields) == 1
            and len(re.findall(r"(?im)^[ \t]*tree\s+", section)) <= 1)


def checked_path(root, relative):
    """Check every component without following links or Windows reparse points."""
    path = root
    parts = safe_path(relative).split("/")
    for index, part in enumerate(parts):
        path = path / part
        info = path.lstat()
        if is_redirect(info):
            raise UnsafePath()
        if index < len(parts) - 1 and not stat.S_ISDIR(info.st_mode):
            raise UnsafePath()
    return path, info


def working_read(root, path):
    file, info = checked_path(root, path)
    if not stat.S_ISREG(info.st_mode):
        raise UnsafePath()
    return file.read_bytes()


def working_inventory(root, directory, issue):
    """Enumerate only historical directories, without following reparse points."""
    pending = [directory]
    files = set()
    while pending:
        path = pending.pop()
        try:
            file, info = checked_path(root, path)
            if stat.S_ISDIR(info.st_mode):
                pending.extend(sorted((path + "/" + item.name for item in file.iterdir()), reverse=True))
            elif stat.S_ISREG(info.st_mode):
                files.add(path)
            else:
                raise UnsafePath()
        except FileNotFoundError:
            continue
        except UnsafePath:
            issue("HISTORY_UNSAFE_PATH", path, "Unsafe historical input")
        except OSError:
            issue("HISTORY_UNAVAILABLE", path, "Cannot enumerate historical inputs")
    return files


def checksum_entries(data, evidence):
    entries = {}
    for line in data.decode("ascii").splitlines():
        match = re.fullmatch(r"([0-9a-fA-F]{64})  (.+)", line)
        if not match:
            raise ValueError("Malformed historical checksum entry")
        path = safe_path(EVIDENCE + "/" + match[2])
        if "/" in match[2] or path not in evidence or path == CHECKSUMS or path in entries:
            raise ValueError("Unexpected or ambiguous historical checksum reference")
        entries[path] = match[1].lower()
    if not entries:
        raise ValueError("Historical checksum list is empty")
    return entries


def report_entry(data, evidence):
    batch = load_json(data, "raw")
    if not isinstance(batch, dict):
        raise ValueError("Invalid historical batch")
    path = safe_path(batch.get("originalReportReference"))
    digest = batch.get("originalReportSha256")
    if path not in evidence or not isinstance(digest, str) or not SHA256.fullmatch(digest):
        raise ValueError("Invalid historical report reference or digest")
    return path, digest.lower()


def digest_matches(data, digest):
    return hashlib.sha256(data).hexdigest() == digest


def reconcile_digests(contents, expected_checksums, expected_reports, evidence, issue):
    if CHECKSUMS in contents:
        try:
            actual = checksum_entries(contents[CHECKSUMS], evidence)
            if actual != expected_checksums:
                issue("HISTORY_CHECKSUM", CHECKSUMS, "Checksum entries differ from pinned list")
            for path, digest in sorted(actual.items()):
                if path in contents and not digest_matches(contents[path], digest):
                    issue("HISTORY_CHECKSUM", path, "Evidence does not match listed checksum")
        except ValueError:
            issue("HISTORY_CHECKSUM", CHECKSUMS, "Invalid historical checksum list")
    for batch, expected in sorted(expected_reports.items()):
        if batch not in contents:
            continue
        try:
            path, digest = report_entry(contents[batch], evidence)
            if (path, digest) != expected:
                issue("HISTORY_REPORT_DIGEST", batch, "Report reference or digest differs from pin")
            if path in contents and not digest_matches(contents[path], digest):
                issue("HISTORY_REPORT_DIGEST", batch, "Evidence does not match report digest")
        except (ValueError, RecursionError, InvalidOperation):
            issue("HISTORY_REPORT_DIGEST", batch, "Invalid historical report reference or digest")


def compare_surface(expected, inventory, read, working, issue):
    for path in sorted(inventory - expected.keys()):
        issue("HISTORY_UNEXPECTED", path, "Unexpected historical input")
    contents = {}
    for path, original in sorted(expected.items()):
        try:
            current = read(path)
        except (FileNotFoundError, KeyError):
            issue("HISTORY_MISSING", path, "Required historical input is missing")
            continue
        except UnsafePath:
            issue("HISTORY_UNSAFE_PATH", path, "Unsafe historical input")
            continue
        except (OSError, HistoryUnavailable):
            issue("HISTORY_UNAVAILABLE", path, "Cannot read historical input")
            continue
        contents[path] = current
        permitted = (working and not path.startswith(EVIDENCE + "/") and b"\r" not in original
                     and current == original.replace(b"\n", b"\r\n"))
        if current != original and not permitted:
            issue("HISTORY_CONTENT", path, "Historical bytes differ from approved representation")
    return contents


def verify_history(root, commit=None, tree=None):
    """Return historical state, sorted diagnostics and observed pinned population."""
    commit = COMMIT if commit is None else commit
    tree = TREE if tree is None else tree
    diagnostics = []
    population = {}

    def reporter(surface):
        def issue(code, path, message):
            item = diagnostic(code, path, "", surface + ": " + message)
            if item not in diagnostics:
                diagnostics.append(item)
        return issue

    authority_issue = reporter("Pinned authority")
    try:
        git = LocalGit(root)
        root = git.root
        git.authority(commit, tree)
        pinned = git.inventory(tree)
        sources = source_paths(git.blob(pinned[SOURCE_INVENTORY]))
        raw = {path for path, (mode, _) in pinned.items()
               if path.startswith(RAW + "/") and mode != "040000"}
        evidence = {path for path, (mode, _) in pinned.items()
                    if path.startswith(EVIDENCE + "/") and mode != "040000"}
        paths = sources | raw | evidence | {SCHEMA}
        if (not raw or not evidence
                or len({path.casefold() for path in paths}) != len(paths)
                or len(paths) != len(sources) + len(raw) + len(evidence) + 1):
            raise ValueError("Invalid historical inventory")
        expected = {safe_path(path): git.blob(pinned[path]) for path in sorted(paths)}
        checksums = checksum_entries(expected[CHECKSUMS], evidence)
        reports = {path: report_entry(expected[path], evidence) for path in sorted(raw)}
        population = {"original_sources": len(sources), "raw_batches": len(raw),
                      "evidence_artifacts": len(evidence), "governed_inputs": len(paths)}
        reconcile_digests(expected, checksums, reports, evidence, authority_issue)
    except (OSError, HistoryUnavailable, ValueError, KeyError, RecursionError, InvalidOperation) as error:
        message = str(error) if isinstance(error, HistoryUnavailable) else "Cannot establish historical authority inventory or required digest metadata"
        authority_issue("HISTORY_UNAVAILABLE", "", message)
        return "ERROR", sorted_diagnostics(diagnostics), population

    surfaces = []
    try:
        head = git.run("rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
        committed = git.inventory(head)
        expected_aliases = {path.casefold() for path in expected}
        # Keep exact Git identities so aliases remain unexpected entries.
        inventory = {path for path, (mode, _) in committed.items()
                     if mode != "040000"
                     and (governed(path) or path.casefold() in expected_aliases)}
        issue = reporter("HEAD")
        for path in sorted(inventory - expected.keys()):
            if committed[path][0] not in REGULAR_MODES:
                issue("HISTORY_UNSAFE_PATH", path, "Unsafe historical input")
        surfaces.append(("HEAD", inventory, lambda path: git.blob(committed[path]), False))
    except (HistoryUnavailable, ValueError):
        reporter("HEAD")("HISTORY_UNAVAILABLE", "", "Cannot establish committed candidate inventory")
    issue = reporter("Working copy")
    inventory = working_inventory(root, RAW, issue) | working_inventory(root, EVIDENCE, issue)
    surfaces.append(("Working copy", inventory, lambda path: working_read(root, path), True))
    for surface, inventory, read, working in surfaces:
        issue = reporter(surface)
        contents = compare_surface(expected, inventory, read, working, issue)
        reconcile_digests(contents, checksums, reports, evidence, issue)
        try:
            if not pin_matches(read(MANIFEST), commit, tree):
                issue("HISTORY_PIN", MANIFEST, "Historical pin declaration is invalid or ambiguous")
        except (FileNotFoundError, KeyError, UnsafePath):
            issue("HISTORY_PIN", MANIFEST, "Historical pin declaration is missing or unsafe")
        except (OSError, HistoryUnavailable):
            issue("HISTORY_UNAVAILABLE", MANIFEST, "Cannot read historical pin declaration")

    state = ("ERROR" if any(item["code"] == "HISTORY_UNAVAILABLE" for item in diagnostics)
             else "FAILED" if diagnostics else "VERIFIED")
    return state, sorted_diagnostics(diagnostics), population
