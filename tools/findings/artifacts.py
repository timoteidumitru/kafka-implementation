"""Strict artifact handling."""
import json
import os
import re
import stat
from decimal import Decimal


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate decoded object property: {json.dumps(key)}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"Nonfinite JSON constant: {value}")


def canonical_integer(token):
    if token == "-0":
        raise ValueError("Canonical integer token -0 violates the digits-only grammar")
    return int(token)


def check_scalars(value):
    if isinstance(value, str):
        value.encode("utf-8", errors="strict")
    elif isinstance(value, dict):
        for key, item in value.items():
            check_scalars(key)
            check_scalars(item)
    elif isinstance(value, list):
        for item in value:
            check_scalars(item)


def load_json(data, category):
    """Decode bytes without silently repairing invalid text or JSON."""
    if data.startswith(b"\xef\xbb\xbf"):
        raise ValueError("UTF-8 BOM is prohibited")
    if category != "raw" and (b"\r" in data or not data.endswith(b"\n")):
        raise ValueError("Canonical JSON requires LF and a final newline")
    value = json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                       parse_constant=reject_constant, parse_float=Decimal,
                       parse_int=canonical_integer if category in ("records", "mappings") else int)
    check_scalars(value)
    return value



GROUP = r"S(?:0[1-9]|1[0-2])"
NUMBER = r"(?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2,})"
PREFIX = "audit/findings/"
PATTERNS = {
    "raw": rf"raw/{GROUP}/batch-{NUMBER}\.json",
    "records": rf"canonical/records/batch-{NUMBER}\.json",
    "mappings": rf"canonical/mappings/{GROUP}/batch-{NUMBER}\.json",
    "amendments": rf"canonical/amendments/change-{NUMBER}\.json",
    "pilot": r"canonical/pilot/fragments\.json",
}


def classify(path):
    if path.startswith(PREFIX):
        for category, pattern in PATTERNS.items():
            if re.fullmatch(pattern, path[len(PREFIX):]):
                return category
    return None


class InputError(Exception):
    """A required input could not be accessed."""

    def __init__(self, path):
        self.path = path
        super().__init__(f"Cannot access required repository input: {path}")


def is_redirect(info):
    return (stat.S_ISLNK(info.st_mode)
            or bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT))


def discover(root):
    """Return sorted repository-relative JSON paths, including unexpected ones."""
    root = root.absolute()
    findings = root / PREFIX
    for path in (root / "audit", findings):
        if is_redirect(path.lstat()):
            raise InputError(path.relative_to(root).as_posix())
    for required in ("raw", "canonical"):
        if not (findings / required).is_dir():
            raise InputError(PREFIX + required)

    def walk_error(error):
        raise InputError(PREFIX) from error

    paths = []
    for directory, dirs, files in os.walk(findings, onerror=walk_error):
        for name in dirs + files:
            path = root / directory / name
            relative = path.relative_to(root).as_posix()
            info = path.lstat()
            if is_redirect(info):
                raise InputError(relative)
            if name in files and path.suffix.lower() == ".json":
                if not stat.S_ISREG(info.st_mode):
                    raise InputError(relative)
                paths.append(relative)
    paths.sort()
    if not any(classify(path) == "raw" for path in paths):
        raise InputError(PREFIX + "raw")
    return paths


def read_artifact(root, path, category):
    try:
        data = (root / path).read_bytes()
    except OSError as error:
        raise InputError(path) from error
    return load_json(data, category)
