"""Structural, identity and basic reference validation."""
import re
from collections import Counter, defaultdict

from artifacts import GROUP, NUMBER, classify
from evidence import InvalidLocations, array_items, validate_evidence
from relationships import validate_relationships
from structure import (CANONICAL_ID, DISPOSITIONS, coverage_structure, edge_structure,
                       record_structure, unique_edges)

RAW_ID = re.compile(rf"RAW-({GROUP})-({NUMBER})")
RAW_NUMERIC = re.compile(rf"RAW-({GROUP})-([0-9]+)")
PAYLOADS = {"records": "records", "mappings": "coverage", "amendments": "amendment"}


def diagnostic(code, path, pointer, message):
    return {"code": code, "path": path, "pointer": pointer, "message": message}


def sorted_diagnostics(items):
    return sorted(items, key=lambda item: (item["path"], item["pointer"],
                                           item["code"], item["message"]))


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def positive_integer(value):
    return type(value) is int and value > 0


def nonempty_array(value):
    return isinstance(value, list) and bool(value)


def nullable_text(value):
    return value is None or nonblank(value)


def text_array(value):
    return isinstance(value, list) and all(nonblank(item) for item in value)


RAW_FIELDS = {
    "batchId": nonblank, "assignmentId": nonblank, "sourceGroupId": nonblank,
    "originalReportReference": nullable_text, "originalReportSha256": nullable_text,
    "extractionCommit": nullable_text, "persistenceBaseCommit": nullable_text,
    "continuationCommit": nullable_text, "reviewReference": nullable_text,
    "coverage": nonblank, "limitations": text_array,
    "recordCount": positive_integer, "occurrences": nonempty_array,
}


class ArtifactChecks:
    """Attach diagnostics to the current file and JSON Pointer."""

    def __init__(self, path, diagnostics):
        self.path = path
        self.diagnostics = diagnostics

    def issue(self, code, pointer, message):
        self.diagnostics.append(diagnostic(code, self.path, pointer, message))

    def field(self, obj, key, predicate, parent=""):
        pointer = parent + "/" + key
        if key not in obj:
            self.issue("REQUIRED_FIELD", pointer, "Required field is missing")
        elif not predicate(obj[key]):
            self.issue("FIELD_TYPE", pointer, "Field has an invalid type or value")
        else:
            return obj[key]
        return None

    def object(self, value, pointer):
        if not isinstance(value, dict):
            self.issue("FIELD_TYPE", pointer, "Expected an object")
            return False
        return True

    def unique(self, value, seen, pointer, code):
        if value in seen:
            self.issue(code, pointer, "Identity or key already occurs")
        seen.add(value)

    def envelope(self, obj, allowed):
        for key in sorted(obj.keys() - allowed):
            token = key.replace("~", "~0").replace("/", "~1")
            self.issue("UNEXPECTED_FIELD", "/" + token, "Unexpected envelope field")

    def version(self, obj):
        if "schemaVersion" not in obj:
            self.issue("REQUIRED_FIELD", "/schemaVersion", "Required field is missing")
        elif obj["schemaVersion"] != "1.0.0":
            self.issue("UNSUPPORTED_VERSION", "/schemaVersion", "Expected version 1.0.0")


def raw_checks(check, batch, state):
    group = check.path.split("/")[-2]
    values = {key: check.field(batch, key, predicate)
              for key, predicate in RAW_FIELDS.items()}
    batch_id = values["batchId"]
    if batch_id is not None:
        state["batch_ids"][batch_id].append((check.path, "/batchId"))
    if values["sourceGroupId"] is not None and values["sourceGroupId"] != group:
        check.issue("SOURCE_GROUP_MISMATCH", "/sourceGroupId", "Expected path source group")
    occurrences = batch.get("occurrences")
    if not isinstance(occurrences, list):
        return
    if values["recordCount"] is not None and values["recordCount"] != len(occurrences):
        check.issue("RAW_COUNT_MISMATCH", "/recordCount", "Declared count differs from array length")
    for index, occurrence in enumerate(occurrences):
        pointer = f"/occurrences/{index}"
        if not check.object(occurrence, pointer):
            continue
        identity = check.field(occurrence, "rawId", nonblank, pointer)
        if identity is not None:
            numeric = RAW_NUMERIC.fullmatch(identity)
            if numeric and numeric[2].lstrip("0"):
                sequence = (numeric[1], numeric[2].lstrip("0"))
                state["raw_sequences"][sequence].append((check.path, pointer + "/rawId"))
            match = RAW_ID.fullmatch(identity)
            if not match:
                check.issue("RAW_ID_FORMAT", pointer + "/rawId", "Invalid raw identity")
            else:
                check.unique(identity, state["raw_ids"], pointer + "/rawId", "DUPLICATE_RAW_ID")
                state["raw_lookup"][identity].append((check.path, pointer, occurrence))
                if match[1] != group:
                    check.issue("SOURCE_GROUP_MISMATCH", pointer + "/rawId", "Expected path source group")
        refs = check.field(occurrence, "sourceReferences", nonempty_array, pointer)
        if refs and check.object(refs[0], pointer + "/sourceReferences/0"):
            source = check.field(refs[0], "sourceId", nonblank, pointer + "/sourceReferences/0")
            if source is not None and source != group:
                check.issue("SOURCE_GROUP_MISMATCH", pointer + "/sourceReferences/0/sourceId",
                            "First source reference must match the path source group")


def record_checks(check, records, state):
    for index, record in enumerate(records):
        pointer = f"/records/{index}"
        if not check.object(record, pointer):
            continue
        record_structure(check, record, pointer)
        identity = check.field(record, "id", nonblank, pointer)
        if identity is not None:
            if not CANONICAL_ID.fullmatch(identity):
                check.issue("CANONICAL_ID_FORMAT", pointer + "/id", "Invalid canonical identity")
            else:
                check.unique(identity, state["canonical_ids"], pointer + "/id",
                             "DUPLICATE_CANONICAL_ID")
                state["record_lookup"][identity].append((check.path, pointer, record))


def mapping_checks(check, entries, state):
    group = check.path.split("/")[-2]
    for index, entry in enumerate(entries):
        pointer = f"/coverage/{index}"
        if not check.object(entry, pointer):
            continue
        coverage_structure(check, entry, pointer)
        identity = check.field(entry, "rawId", nonblank, pointer)
        state["coverage_lookup"][identity].append((check.path, pointer, entry))
        if identity is not None:
            key_pointer = pointer + "/rawId"
            check.unique(identity, state["coverage_keys"], key_pointer, "DUPLICATE_COVERAGE")
            match = RAW_ID.fullmatch(identity)
            if not match:
                check.issue("RAW_ID_FORMAT", key_pointer, "Invalid raw identity")
            elif match[1] != group:
                check.issue("SOURCE_GROUP_MISMATCH", key_pointer, "Expected path source group")
            elif identity not in state["raw_ids"]:
                check.issue("UNKNOWN_RAW_ID", key_pointer, "Raw identity does not exist")
            else:
                state["covered_ids"].add(identity)
        disposition = check.field(entry, "disposition", nonblank, pointer)
        if disposition is not None and disposition not in DISPOSITIONS:
            check.issue("COVERAGE_DISPOSITION", pointer + "/disposition", "Unknown coverage disposition")
        if "edges" in entry:
            edges = check.field(entry, "edges", nonempty_array, pointer)
            unique_edges(check, edges or [], pointer)
            for edge_index, edge in enumerate(edges or []):
                edge_pointer = f"{pointer}/edges/{edge_index}"
                if not check.object(edge, edge_pointer):
                    continue
                edge_structure(check, edge, edge_pointer)
                target = check.field(edge, "target", nonblank, edge_pointer)
                if target is not None:
                    if not CANONICAL_ID.fullmatch(target):
                        check.issue("CANONICAL_ID_FORMAT", edge_pointer + "/target", "Invalid canonical identity")
                    elif target not in state["canonical_ids"]:
                        check.issue("UNKNOWN_CANONICAL_ID", edge_pointer + "/target",
                                    "Canonical target does not exist")


def validate_artifacts(artifacts, discovered_paths=None):
    diagnostics = []
    state = {name: set() for name in ("raw_ids", "canonical_ids",
                                    "coverage_keys", "covered_ids")}
    for name in ("raw_lookup", "record_lookup", "coverage_lookup", "raw_sequences", "batch_ids"):
        state[name] = defaultdict(list)
    # All identities must be collected before checking mapping references.
    for category in ("raw", "records", "amendments", "mappings"):
        for path, batch in sorted(artifacts.items()):
            if classify(path) != category:
                continue
            check = ArtifactChecks(path, diagnostics)
            if not check.object(batch, ""):
                continue
            check.version(batch)
            if category == "raw":
                check.envelope(batch, set(RAW_FIELDS) | {"schemaVersion"})
                raw_checks(check, batch, state)
                continue
            check.field(batch, "review", nonblank)
            payload = PAYLOADS[category]
            check.envelope(batch, {"schemaVersion", "review", payload})
            if any(key != payload and key in batch for key in PAYLOADS.values()):
                check.issue("WRONG_PAYLOAD", "", "Payload does not match artifact location")
            if category == "amendments":
                check.field(batch, payload, lambda value: isinstance(value, dict))
                continue
            items = check.field(batch, payload, nonempty_array)
            if items is not None:
                if category == "records":
                    record_checks(check, items, state)
                else:
                    mapping_checks(check, items, state)
    # Every participant in a collision is ambiguous, including the first.
    for name, code in (("batch_ids", "DUPLICATE_BATCH_ID"),
                       ("raw_sequences", "DUPLICATE_RAW_SEQUENCE")):
        for locations in state[name].values():
            if len(locations) > 1:
                for path, pointer in locations:
                    ArtifactChecks(path, diagnostics).issue(code, pointer, "Identity or key already occurs")
    invalid = InvalidLocations(diagnostics)
    account_edges = validate_evidence(state, diagnostics, ArtifactChecks, invalid)
    validate_relationships(state["record_lookup"], invalid, account_edges,
                           diagnostics, ArtifactChecks)
    return sorted_diagnostics(diagnostics), population(artifacts, state, discovered_paths)



def population(artifacts, state, discovered_paths):
    paths = artifacts if discovered_paths is None else discovered_paths
    categories = Counter(classify(path) for path in paths)
    groups = {path.split("/")[-2] for path in paths if classify(path) == "raw"}
    dispositions = dict.fromkeys(DISPOSITIONS, 0)
    raw_count = coverage_count = 0
    active_count = account_count = edge_count = pair_count = supersession_steps = 0
    link_counts = dict.fromkeys(("DEPENDS_ON", "QUALIFIES", "SUPERSEDES", "CONTRADICTS",
                                "OVERLAPS", "MERGED_INTO", "SPLIT_INTO"), 0)
    for path, batch in artifacts.items():
        if not isinstance(batch, dict):
            continue
        category = classify(path)
        if category == "raw" and isinstance(batch.get("occurrences"), list):
            raw_count += len(batch["occurrences"])
        elif category == "records":
            for _, record in array_items(batch.get("records")):
                if not isinstance(record, dict):
                    continue
                active_count += record.get("lifecycle") == "ACTIVE"
                account_count += sum(1 for _ in array_items(record.get("historical")))
                for _, link in array_items(record.get("links")):
                    if not isinstance(link, dict):
                        continue
                    kind = link.get("type")
                    if isinstance(kind, str) and kind in link_counts:
                        link_counts[kind] += 1
                        if kind == "SUPERSEDES":
                            pair_count += sum(1 for _ in array_items(link.get("accounts")))
        elif category == "mappings" and isinstance(batch.get("coverage"), list):
            coverage_count += len(batch["coverage"])
            for entry in batch["coverage"]:
                if isinstance(entry, dict):
                    for _, edge in array_items(entry.get("edges")):
                        edge_count += 1
                        if isinstance(edge, dict) and edge.get("role") == "SUPERSEDES":
                            supersession_steps += 1
                    disposition = entry.get("disposition")
                    if isinstance(disposition, str) and disposition in dispositions:
                        dispositions[disposition] += 1
    authoritative = sum(categories[key] for key in PAYLOADS)
    return {
        "historical_source_groups": len(groups),
        "historical_raw_batches": categories["raw"],
        "historical_raw_occurrences": raw_count,
        "unique_raw_ids": len(state["raw_ids"]),
        "canonical_identities": len(state["canonical_ids"]),
        "active_identities": active_count,
        "historical_accounts": account_count,
        "evidence_mapping_edges": edge_count,
        "canonical_relationships": sum(link_counts.values()),
        "relationship_types": link_counts,
        "evidence_supersession_edges": supersession_steps,
        "explicit_supersession_pairs": pair_count,
        "coverage_entries": coverage_count,
        "coverage_dispositions": dispositions,
        "unique_valid_coverage_ids": len(state["covered_ids"]),
        "historical_occurrences_outside_coverage": len(state["raw_ids"] - state["covered_ids"]),
        "authoritative_record_batches": categories["records"],
        "authoritative_mapping_batches": categories["mappings"],
        "authoritative_amendment_files": categories["amendments"],
        "authoritative_json_files": authoritative,
        "historical_pilot_fragments_json": categories["pilot"],
        "all_canonical_json_files": sum(path.startswith("audit/findings/canonical/") for path in paths),
    }
