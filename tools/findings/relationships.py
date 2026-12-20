"""Validate resolved canonical relationships and snapshot graph integrity."""
from collections import defaultdict

from evidence import array_items, resolve_account, resolve_unique

GRAPH_CODES = {
    "DEPENDS_ON": "DEPENDENCY_CYCLE",
    "SUPERSEDES": "IDENTITY_SUPERSESSION_CYCLE",
    "MERGED_INTO": "SUCCESSOR_CYCLE",
    "SPLIT_INTO": "SUCCESSOR_CYCLE",
}
ACCOUNT_CYCLE = "ACCOUNT_SUPERSESSION_CYCLE"


def report_cycle(edges, code, diagnostics, checks):
    """Traverse every component, reporting the first deterministic back edge."""
    adjacency = defaultdict(list)
    for source, target, path, pointer in edges:
        adjacency[source].append((target, path, pointer))
        adjacency.setdefault(target, [])
    for outgoing in adjacency.values():
        outgoing.sort()

    # Absent = white, active = grey, completed = black.
    colours = {}
    reported = False
    for root in sorted(adjacency):
        if root in colours:
            continue
        colours[root] = "grey"
        stack = [(root, iter(adjacency[root]))]
        while stack:
            vertex, outgoing = stack[-1]
            edge = next(outgoing, None)
            if edge is None:
                colours[vertex] = "black"
                stack.pop()
                continue
            target, path, pointer = edge
            if target not in colours:
                colours[target] = "grey"
                stack.append((target, iter(adjacency[target])))
            elif colours[target] == "grey" and not reported:
                active = [item[0] for item in stack]
                witness = active[active.index(target):] + [target]
                checks(path, diagnostics).issue(
                    code, pointer, "Cycle: " + " -> ".join(map(str, witness)))
                reported = True


def validate_relationships(records, invalid, account_edges, diagnostics, checks):
    """Resolve all targets once and build graphs from fixed structural eligibility."""
    graphs = defaultdict(list)
    graphs[ACCOUNT_CYCLE].extend(account_edges)
    predecessors = defaultdict(dict)
    for identity, candidates in records.items():
        owner = resolve_unique(records, identity, invalid)
        for path, pointer, record in candidates:
            if invalid.envelope_invalid(path):
                continue
            check = checks(path, diagnostics)
            for index, link in array_items(record.get("links")):
                if not isinstance(link, dict):
                    continue
                at = f"{pointer}/links/{index}"
                target_id = link.get("target")
                target = resolve_unique(records, target_id, invalid)
                if target is None:
                    check.issue("TARGET_RESOLUTION", at + "/target",
                                "Target must resolve to exactly one valid canonical record")
                    continue
                kind = link.get("type")
                eligible = owner is record
                if eligible and isinstance(kind, str) and kind in GRAPH_CODES:
                    edge = (identity, target_id, path, at + "/target")
                    graphs[GRAPH_CODES[kind]].append(edge)
                    if kind == "MERGED_INTO":
                        predecessors[target_id][identity] = edge
                # Preserve external earlier-slot diagnostics even for structurally
                # invalid owners. Only an eligible pair supplies a graph edge.
                if kind != "SUPERSEDES":
                    continue
                for pair_index, pair in array_items(link.get("accounts")):
                    if not isinstance(pair, dict):
                        continue
                    pair_at = f"{at}/accounts/{pair_index}"
                    earlier = resolve_account(check, target, pair.get("earlier"),
                                              pair_at + "/earlier")
                    if eligible and earlier is not None:
                        graphs[ACCOUNT_CYCLE].append(
                            ((identity, pair["later"]), (target_id, pair["earlier"]),
                             path, pair_at))

    for target, incoming in sorted(predecessors.items()):
        if len(incoming) < 2:
            _, _, path, pointer = next(iter(incoming.values()))
            checks(path, diagnostics).issue(
                "MERGE_PREDECESSOR_CARDINALITY", pointer,
                f"Merge target {target} requires at least two distinct predecessors")

    for code, edges in sorted(graphs.items()):
        report_cycle(edges, code, diagnostics, checks)
