"""Local structural rules from canonical contract 1.0.0."""
import re

BASES = ("OBSERVATION", "FINDING", "HYPOTHESIS", "GAP", "PROPOSAL",
         "REMEDIATION", "DEFERRAL", "INSUFFICIENT")
COMPONENTS = ("ORDER", "PAYMENT", "INVENTORY", "NOTIFICATION", "SHARED_EVENTS",
              "API_GATEWAY", "EUREKA", "KAFKA", "MYSQL", "INFRASTRUCTURE",
              "OBSERVABILITY", "BUILD", "PLATFORM", "UNKNOWN")
CONCERNS = ("STATE", "TRANSACTIONS", "IDEMPOTENCY", "CONCURRENCY", "PUBLICATION",
            "DELIVERY", "EVENT_CONTRACT", "RECOVERY", "DATA", "SECURITY",
            "RESILIENCE", "CONFIGURATION", "DEPLOYMENT", "OBSERVABILITY",
            "BUILD", "TESTING", "GOVERNANCE", "OTHER")
STATES = ("NOT_ASSESSED", "SUPPORTED", "CONTRADICTED", "INCONCLUSIVE")
DISPOSITION = ("UNDECIDED", "PROPOSED", "PLANNED", "DEFERRED", "DECLINED", "COMPLETED")
APPROVAL = ("PENDING", "APPROVED", "REJECTED", "WITHDRAWN")
LIFECYCLE = ("ACTIVE", "MERGED", "SPLIT", "RETIRED")
CANONICAL_ID = re.compile(r"CAF-(?!0000$)(?:[0-9]{4}|[1-9][0-9]{4,})")
KIND_REQUIREMENTS = {
    "DEFICIENCY": ("mechanism consequence", ("FINDING",)),
    "SAFEGUARD": ("mechanism consequence", ("OBSERVATION", "REMEDIATION")),
    "RISK_HYPOTHESIS": ("mechanism consequence uncertainty", ("HYPOTHESIS",)),
    "VERIFICATION_GAP": ("uncertainty consequence", ("GAP",)),
    "IMPROVEMENT": ("mechanism consequence", ("PROPOSAL",)),
    "DECISION_QUESTION": ("consequence uncertainty", ("PROPOSAL",)),
}
DISPOSITIONS = ("MAPPED", "PARTIALLY_MAPPED", "CONTEXT_ONLY",
                "NO_STANDALONE_CONCERN", "UNRESOLVED")
ROLES = ("SUPPORTS", "CONTRADICTS", "DOCUMENTS_REMEDIATION", "DOCUMENTS_DEFERRAL",
         "SUPERSEDES", "CONTEXT")
GAPS = ("ME-01", "ME-02", "ME-03", "ME-04", "ME-05")


def text(value):
    return (isinstance(value, str) and bool(value.strip())
            and not any(0xD800 <= ord(char) <= 0xDFFF for char in value))


def integer(value):
    return type(value) is int and value >= 0


def enum(values):
    return lambda value: isinstance(value, str) and value in values


def closed(check, obj, pointer, allowed):
    for key in sorted(obj.keys() - set(allowed.split())):
        token = key.replace("~", "~0").replace("/", "~1")
        check.issue("UNEXPECTED_FIELD", pointer + "/" + token, "Unexpected object field")


def fields(check, obj, pointer, required="", optional=""):
    for key in required.split():
        check.field(obj, key, text, pointer)
    for key in optional.split():
        if key in obj:
            check.field(obj, key, text, pointer)


def presence(check, obj, key, pointer, required):
    if required and key not in obj:
        check.issue("REQUIRED_FIELD", pointer + "/" + key, "Conditionally required field is missing")
    elif not required and key in obj:
        check.issue("PROHIBITED_FIELD", pointer + "/" + key, "Field is prohibited in this state")


def array(check, obj, key, pointer, predicate=None, item_check=None, required=True):
    if not required and key not in obj:
        return
    values = check.field(obj, key, lambda value: isinstance(value, list) and bool(value), pointer)
    if values is None:
        return
    previous = []
    for index, value in enumerate(values):
        at = f"{pointer}/{key}/{index}"
        if value in previous:
            check.issue("DUPLICATE_ITEM", at, "Array item already occurs")
        previous.append(value)
        if item_check is not None:
            if check.object(value, at):
                item_check(check, value, at)
        elif not predicate(value):
            check.issue("FIELD_TYPE", at, "Array item has an invalid type or value")


def issue(check, obj, pointer):
    closed(check, obj, pointer, "number role source rationale")
    fields(check, obj, pointer, "source rationale")
    check.field(obj, "number", lambda value: integer(value) and 8 <= value <= 12, pointer)
    check.field(obj, "role", enum(("SCOPE", "DEPENDENCY", "GOVERNANCE")), pointer)
    if obj.get("number") == 12 and obj.get("role") in ("SCOPE", "DEPENDENCY"):
        check.issue("ISSUE_ROLE", pointer + "/role", "Issue 12 is governance only")


def account(check, obj, pointer):
    closed(check, obj, pointer, "baseline account basis")
    fields(check, obj, pointer, "baseline account")
    check.field(obj, "basis", enum(BASES), pointer)


def assessment(check, obj, pointer):
    closed(check, obj, pointer, "state baseline evidence limits")
    check.field(obj, "state", enum(STATES), pointer)
    fields(check, obj, pointer, optional="baseline limits")
    array(check, obj, "evidence", pointer, text, required=False)
    state = obj.get("state")
    if state in STATES:
        for key in ("baseline", "evidence", "limits"):
            presence(check, obj, key, pointer, state != "NOT_ASSESSED")


def pair(check, obj, pointer):
    closed(check, obj, pointer, "later earlier")
    check.field(obj, "later", integer, pointer)
    check.field(obj, "earlier", integer, pointer)


def link(check, obj, pointer):
    closed(check, obj, pointer, "type target scope rationale evidence accounts")
    link_type = check.field(obj, "type", enum(("DEPENDS_ON", "QUALIFIES", "SUPERSEDES",
                                              "CONTRADICTS", "OVERLAPS", "MERGED_INTO",
                                              "SPLIT_INTO")), pointer)
    check.field(obj, "target", lambda value: text(value) and CANONICAL_ID.fullmatch(value), pointer)
    fields(check, obj, pointer, "scope rationale")
    array(check, obj, "evidence", pointer, text)
    array(check, obj, "accounts", pointer, item_check=pair, required=False)
    if link_type is not None and link_type != "SUPERSEDES":
        presence(check, obj, "accounts", pointer, False)


def record_conditions(check, obj, pointer):
    kind = obj.get("kind")
    if isinstance(kind, str) and kind in KIND_REQUIREMENTS:
        required, bases = KIND_REQUIREMENTS[kind]
        for key in required.split():
            if key not in obj:
                presence(check, obj, key, pointer, True)
        history = obj.get("historical")
        if isinstance(history, list) and history and not any(
                isinstance(item, dict) and item.get("basis") in bases for item in history):
            check.issue("HISTORICAL_BASIS", pointer + "/historical", "Required account basis is absent")
        presence(check, obj, "approval", pointer, kind == "DECISION_QUESTION")
        if kind == "DECISION_QUESTION" and obj.get("approval") in APPROVAL[1:]:
            if "decisionRef" not in obj:
                presence(check, obj, "decisionRef", pointer, True)
    disposition = obj.get("disposition")
    if disposition in DISPOSITION:
        presence(check, obj, "dispositionRef", pointer, disposition != "UNDECIDED")
    components = obj.get("components")
    if isinstance(components, list) and "UNKNOWN" in components and len(components) > 1:
        check.issue("COMPONENT_COMBINATION", pointer + "/components", "UNKNOWN must occur alone")
    link_conditions(check, obj, pointer)


def link_conditions(check, obj, pointer):
    links = obj.get("links", [])
    if not isinstance(links, list):
        return
    owner = obj.get("id")
    history = obj.get("historical")
    seen = []
    merges = []
    splits = []
    for index, item in enumerate(links):
        if not isinstance(item, dict):
            continue
        at = f"{pointer}/links/{index}"
        link_type, target, scope = (item.get(key) for key in ("type", "target", "scope"))
        if text(target) and CANONICAL_ID.fullmatch(target):
            if link_type == "MERGED_INTO":
                merges.append(target)
            elif link_type == "SPLIT_INTO":
                splits.append(target)
            if text(owner) and CANONICAL_ID.fullmatch(owner):
                if owner == target:
                    check.issue("SELF_LINK", at + "/target", "Link targets its own identity")
                elif link_type in ("CONTRADICTS", "OVERLAPS") and (
                        len(owner), owner) > (len(target), target):
                    check.issue("LINK_OWNER", at + "/target", "Symmetric link must have lower owner ID")
        accounts = item.get("accounts")
        if isinstance(history, list) and isinstance(accounts, list):
            for pair_index, value in enumerate(accounts):
                later = value.get("later") if isinstance(value, dict) else None
                if integer(later) and later >= len(history):
                    check.issue("ACCOUNT_INDEX", f"{at}/accounts/{pair_index}/later",
                                "Later index exceeds the owner historical array bounds")
        key = (link_type, target, scope)
        if all(text(value) for value in key):
            if key in seen:
                check.issue("DUPLICATE_LINK", at, "Link key already occurs")
            seen.append(key)
    lifecycle = obj.get("lifecycle")
    if lifecycle in LIFECYCLE:
        valid = ((len(merges) == 1 if lifecycle == "MERGED" else not merges)
                 and (len(set(splits)) >= 2 if lifecycle == "SPLIT" else not splits))
        if not valid:
            check.issue("SUCCESSOR_CARDINALITY", pointer + "/links", "Invalid successor links for lifecycle")


def record_structure(check, obj, pointer):
    closed(check, obj, pointer, "id kind assertion components concern scope significance "
           "mechanism consequence uncertainty historical implementation runtime disposition "
           "dispositionRef approval decisionRef governance issues lifecycle links")
    fields(check, obj, pointer, "assertion scope significance",
           "mechanism consequence uncertainty dispositionRef decisionRef")
    check.field(obj, "kind", enum(KIND_REQUIREMENTS), pointer)
    check.field(obj, "concern", enum(CONCERNS), pointer)
    check.field(obj, "disposition", enum(DISPOSITION), pointer)
    check.field(obj, "lifecycle", enum(LIFECYCLE), pointer)
    if "approval" in obj:
        check.field(obj, "approval", enum(APPROVAL), pointer)
    array(check, obj, "components", pointer, enum(COMPONENTS))
    array(check, obj, "historical", pointer, item_check=account)
    array(check, obj, "governance", pointer, text, required=False)
    array(check, obj, "issues", pointer, item_check=issue, required=False)
    for key in ("implementation", "runtime"):
        value = check.field(obj, key, lambda item: isinstance(item, dict), pointer)
        if value is not None:
            assessment(check, value, pointer + "/" + key)
    array(check, obj, "links", pointer, item_check=link, required=False)
    record_conditions(check, obj, pointer)


def selector(check, obj, pointer):
    selector_type = check.field(obj, "type", enum(("WHOLE", "PART", "TEXT")), pointer)
    if selector_type == "WHOLE":
        closed(check, obj, pointer, "type")
    elif selector_type == "PART":
        closed(check, obj, pointer, "type index")
        check.field(obj, "index", integer, pointer)
    elif selector_type == "TEXT":
        closed(check, obj, pointer, "type pointer start end quote")
        check.field(obj, "pointer", lambda value: text(value) and
                    re.fullmatch(r"/(?:[^~]|~[01])*", value), pointer)
        start = check.field(obj, "start", integer, pointer)
        end = check.field(obj, "end", lambda value: integer(value) and value > 0, pointer)
        check.field(obj, "quote", text, pointer)
        if start is not None and end is not None and start >= end:
            check.issue("SELECTOR_INTERVAL", pointer + "/end", "End must exceed start")


def selector_field(check, obj, pointer):
    value = check.field(obj, "selector", lambda item: isinstance(item, dict), pointer)
    if value is not None:
        selector(check, value, pointer + "/selector")


def remainder(check, obj, pointer):
    closed(check, obj, pointer, "selector reason next gaps")
    fields(check, obj, pointer, "reason next")
    selector_field(check, obj, pointer)
    array(check, obj, "gaps", pointer, enum(GAPS), required=False)


def coverage_structure(check, obj, pointer):
    closed(check, obj, pointer, "rawId disposition rationale edges residual issues")
    fields(check, obj, pointer, "rationale")
    array(check, obj, "residual", pointer, item_check=remainder, required=False)
    array(check, obj, "issues", pointer, item_check=issue, required=False)
    disposition = obj.get("disposition")
    if disposition in DISPOSITIONS:
        presence(check, obj, "residual", pointer,
                 disposition in ("PARTIALLY_MAPPED", "UNRESOLVED"))
        edges = obj.get("edges", [])
        if isinstance(edges, list) and all(isinstance(edge, dict) and edge.get("role") in ROLES
                                           for edge in edges):
            substantive = any(edge["role"] != "CONTEXT" for edge in edges)
            contextual = any(edge["role"] == "CONTEXT" for edge in edges)
            valid = {
                "MAPPED": substantive,
                "PARTIALLY_MAPPED": substantive,
                "CONTEXT_ONLY": contextual and not substantive,
                "NO_STANDALONE_CONCERN": not edges,
                "UNRESOLVED": not substantive,
            }[disposition]
            if not valid:
                check.issue("COVERAGE_CARDINALITY", pointer + "/edges",
                            "Edge roles do not satisfy coverage disposition")


def edge_structure(check, obj, pointer):
    closed(check, obj, pointer, "selector target role rationale scope accountIndex baseline basis "
           "provenance strength dependence origins gaps issues scopeOfChange prior")
    selector_field(check, obj, pointer)
    fields(check, obj, pointer, "rationale scope baseline", "scopeOfChange")
    role = check.field(obj, "role", enum(ROLES), pointer)
    index = check.field(obj, "accountIndex", integer, pointer)
    check.field(obj, "basis", enum(BASES), pointer)
    check.field(obj, "strength", enum(("DIRECT", "INDIRECT", "INSUFFICIENT")), pointer)
    dependence = check.field(obj, "dependence", enum(("ORIGINAL", "DERIVED", "UNKNOWN")), pointer)
    array(check, obj, "provenance", pointer, text)
    array(check, obj, "origins", pointer, text, required=False)
    array(check, obj, "gaps", pointer, enum(GAPS), required=False)
    array(check, obj, "issues", pointer, item_check=issue, required=False)
    prior = check.field(obj, "prior", integer, pointer) if "prior" in obj else None
    if role is not None:
        presence(check, obj, "scopeOfChange", pointer,
                 role in ("DOCUMENTS_REMEDIATION", "DOCUMENTS_DEFERRAL", "SUPERSEDES"))
        presence(check, obj, "prior", pointer, role == "SUPERSEDES")
        if role == "SUPERSEDES" and prior is not None and prior == index:
            check.issue("PRIOR_ACCOUNT", pointer + "/prior", "Prior must differ from accountIndex")
    if dependence is not None:
        presence(check, obj, "origins", pointer, dependence == "DERIVED")


def typed_key(value):
    """Preserve decoded JSON types throughout a projected duplicate key."""
    if isinstance(value, dict):
        return (dict, tuple((key, typed_key(item)) for key, item in sorted(value.items())))
    if isinstance(value, list):
        return (list, tuple(typed_key(item) for item in value))
    return (type(value), value)


def unique_edges(check, edges, pointer):
    # Compared within one coverage entry; rawId is constant here.
    seen = []
    reported = set()
    for index, edge in enumerate(edges):
        if not isinstance(edge, dict):
            continue
        keys = ("selector", "target", "accountIndex", "role", "scope")
        if not all(key in edge for key in keys):
            continue
        identity = tuple(typed_key(edge[key]) for key in keys)
        if "prior" in edge:
            identity += (typed_key(edge["prior"]),)
        for previous, previous_identity in seen:
            if identity == previous_identity:
                check.issue("DUPLICATE_EDGE", f"{pointer}/edges/{index}", "Mapping edge key already occurs")
                if previous not in reported:
                    check.issue("DUPLICATE_EDGE", f"{pointer}/edges/{previous}", "Mapping edge key occurs again")
                    reported.add(previous)
                break
        seen.append((index, identity))
