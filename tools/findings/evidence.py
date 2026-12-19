"""Resolve historical selectors and account references within one snapshot."""
import re

from structure import KIND_REQUIREMENTS, integer, text


def array_items(value):
    return enumerate(value) if isinstance(value, list) else ()


def indexed_item(values, index):
    if isinstance(values, list) and integer(index) and index < len(values):
        return values[index]
    return None


def pointer_value(occurrence, pointer):
    """Walk a syntactically valid plain JSON Pointer without coercing keys."""
    value = occurrence
    tokens = [token.replace("~1", "/").replace("~0", "~")
              for token in pointer[1:].split("/")]
    # Explicit identity fields are references, rather than historical content.
    if tokens[0] in ("rawId", "originalFindingIds", "relatedRawIds", "gapReferences"):
        return None
    if tokens[0] == "sourceReferences" and len(tokens) >= 3 and tokens[2] == "sourceId":
        return None
    for token in tokens:
        if isinstance(value, dict):
            value = value.get(token)
        elif isinstance(value, list) and re.fullmatch(r"0|[1-9][0-9]*", token):
            # Compare lengths before converting arbitrarily long array tokens.
            if len(token) > len(str(len(value))):
                return None
            value = indexed_item(value, int(token))
        else:
            return None
    return value


def resolve_selector(check, occurrence, selector, pointer):
    if not isinstance(selector, dict):
        return
    kind = selector.get("type")
    if kind == "PART":
        index = selector.get("index")
        if integer(index) and not text(indexed_item(occurrence.get("compoundParts"), index)):
            check.issue("PART_RESOLUTION", pointer + "/index",
                        "Index must select an existing nonblank compound part")
    elif kind == "TEXT":
        target = selector.get("pointer")
        if not isinstance(target, str) or not re.fullmatch(r"/(?:[^~]|~[01])*", target):
            return
        value = pointer_value(occurrence, target)
        if not isinstance(value, str):
            check.issue("TEXT_RESOLUTION", pointer + "/pointer",
                        "Pointer must resolve to historical string content")
            return
        start, end = selector.get("start"), selector.get("end")
        if integer(start) and integer(end) and start < end:
            if end > len(value):
                check.issue("TEXT_BOUNDS", pointer + "/end", "End exceeds decoded string length")
            elif selector.get("quote") != value[start:end]:
                check.issue("QUOTE_MISMATCH", pointer + "/quote", "Quote differs from exact decoded slice")


class InvalidLocations:
    """Index existing diagnostics by location and ancestor for bounded lookups."""

    def __init__(self, diagnostics):
        self.envelopes = set()
        self.entries = set()
        self.subtrees = set()
        for item in diagnostics:
            path, pointer = item["path"], item["pointer"]
            tokens = pointer.split("/")
            if len(tokens) <= 2:
                self.envelopes.add(path)
            if len(tokens) >= 3 and tokens[1] == "coverage":
                if len(tokens) < 5 or tokens[3] != "edges":
                    self.entries.add((path, "/".join(tokens[:3])))
            while pointer:
                self.subtrees.add((path, pointer))
                pointer = pointer.rsplit("/", 1)[0]

    def envelope_invalid(self, path):
        return path in self.envelopes

    def invalid(self, path, pointer):
        return self.envelope_invalid(path) or (path, pointer) in self.subtrees

    def entry_invalid(self, path, pointer):
        return (path, pointer) in self.entries


def resolve_unique(lookup, identity, invalid):
    if not isinstance(identity, str):
        return None
    candidates = lookup.get(identity, ())
    if len(candidates) != 1:
        return None
    path, pointer, item = candidates[0]
    if not invalid.invalid(path, pointer):
        return item
    return None


def resolve_account(check, record, index, pointer):
    if not integer(index):
        return None
    account = indexed_item(record.get("historical"), index)
    if not isinstance(account, dict):
        check.issue("ACCOUNT_INDEX", pointer, "Index must select an existing historical account")
        return None
    return account


def resolve_edge(check, edge, pointer, occurrence, records, invalid):
    if occurrence is not None:
        resolve_selector(check, occurrence, edge.get("selector"), pointer + "/selector")
    record = resolve_unique(records, edge.get("target"), invalid)
    if record is None:
        check.issue("TARGET_RESOLUTION", pointer + "/target",
                    "Target must resolve to exactly one valid canonical record")
        return None
    index = edge.get("accountIndex")
    account = resolve_account(check, record, index, pointer + "/accountIndex")
    if edge.get("role") == "SUPERSEDES":
        resolve_account(check, record, edge.get("prior"), pointer + "/prior")
    if account is None:
        return None
    for field in ("baseline", "basis"):
        if edge.get(field) != account.get(field):
            check.issue("ACCOUNT_" + field.upper(), pointer + "/" + field,
                        "Field must exactly match the selected historical account")
    return (edge["target"], index)


def resolve_pairs(check, record, pointer, records, invalid):
    """Resolve explicit earlier pair slots without traversing the link graph."""
    for index, link in array_items(record.get("links")):
        if not isinstance(link, dict) or link.get("type") != "SUPERSEDES":
            continue
        pairs = link.get("accounts")
        if not isinstance(pairs, list) or not pairs:
            continue
        at = f"{pointer}/links/{index}"
        target = resolve_unique(records, link.get("target"), invalid)
        if target is None:
            check.issue("TARGET_RESOLUTION", at + "/target",
                        "Account pair requires exactly one valid target record")
            continue
        for pair_index, pair in enumerate(pairs):
            if isinstance(pair, dict):
                resolve_account(check, target, pair.get("earlier"),
                                f"{at}/accounts/{pair_index}/earlier")


def qualifying_support(record, edge):
    kind = record["kind"]
    return (edge["role"] == "SUPPORTS"
            and edge["basis"] in KIND_REQUIREMENTS[kind][1]
            and edge["strength"] != "INSUFFICIENT"
            and (kind not in ("DEFICIENCY", "SAFEGUARD") or edge["strength"] == "DIRECT"))


def validate_evidence(state, diagnostics, checks):
    invalid = InvalidLocations(diagnostics)
    raw_lookup = state["raw_lookup"]
    records = state["record_lookup"]
    substantive = set()
    required = set()
    for identity, entries in state["coverage_lookup"].items():
        occurrence = resolve_unique(raw_lookup, identity, invalid)
        for path, pointer, entry in entries:
            if invalid.envelope_invalid(path):
                continue
            check = checks(path, diagnostics)
            if occurrence is None:
                check.issue("RAW_RESOLUTION", pointer + "/rawId",
                            "Raw ID must resolve to exactly one valid occurrence")
            for index, edge in array_items(entry.get("edges")):
                if not isinstance(edge, dict):
                    continue
                at = f"{pointer}/edges/{index}"
                before = len(diagnostics)
                endpoint = resolve_edge(check, edge, at, occurrence, records, invalid)
                if (endpoint is None or occurrence is None or len(entries) != 1
                        or invalid.entry_invalid(path, pointer) or invalid.invalid(path, at)
                        or len(diagnostics) != before):
                    continue
                if edge["role"] != "CONTEXT":
                    substantive.add(endpoint)
                record = records[endpoint[0]][0][2]
                if qualifying_support(record, edge):
                    required.add(endpoint[0])
            if occurrence is not None:
                for index, remainder in array_items(entry.get("residual")):
                    if isinstance(remainder, dict):
                        resolve_selector(check, occurrence, remainder.get("selector"),
                                         f"{pointer}/residual/{index}/selector")
    for identity, candidates in records.items():
        for path, pointer, candidate in candidates:
            if invalid.envelope_invalid(path):
                continue
            resolve_pairs(checks(path, diagnostics), candidate, pointer, records, invalid)
        record = resolve_unique(records, identity, invalid)
        if record is None:
            continue
        path, pointer, _ = candidates[0]
        check = checks(path, diagnostics)
        for index, _ in enumerate(record["historical"]):
            if (identity, index) not in substantive:
                check.issue("ACCOUNT_SUPPORT", f"{pointer}/historical/{index}",
                            "Historical account requires a resolved substantive incoming edge")
        if identity not in required:
            check.issue("REQUIRED_SUPPORT", pointer + "/historical",
                        "Record kind requires a qualifying SUPPORTS edge")
