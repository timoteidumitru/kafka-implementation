"""Read-only validator for architectural evidence."""
import argparse
from decimal import InvalidOperation
import json
from pathlib import Path
import sys

# Keep direct invocations read-only even if the caller omitted -B.
sys.dont_write_bytecode = True

from artifacts import InputError, classify, discover, read_artifact
from validation import diagnostic, sorted_diagnostics, validate_artifacts

IMPLEMENTED = (
    "artifact discovery and location classification",
    "strict UTF-8 and JSON decoding, canonical line endings",
    "supported version and basic batch envelope",
    "raw and canonical identity syntax and uniqueness",
    "raw batch IDs, numeric sequences, counts and source groups",
    "coverage uniqueness, disposition vocabulary and raw references",
    "mapping edge canonical target references",
    "derived population accounting",
    "canonical record, account, assessment, issue, link and pair structure",
    "record kind, disposition, approval and local lifecycle conditions",
    "coverage disposition cardinality and residual structure",
    "mapping edge, selector shape, local bounds and conditional fields",
    "digits-only canonical integer grammar (lexical negative zero)",
    "unique historical occurrence and canonical record resolution",
    "WHOLE, PART and TEXT selector resolution, scalar bounds and exact quotes",
    "mapping account and prior indices, explicit external account pair bounds",
    "exact selected account baseline and basis correspondence",
    "substantive incoming account support and qualifying SUPPORTS per record kind",
    "unique eligible targets for all canonical relationships",
    "distinct incoming merge predecessor multiplicity",
    "dependency, identity supersession, combined successor and combined account supersession cycle detection",
)
DEFERRED = (
    "comprehensive nested historical raw and amendment validation",
    "semantic evidence sufficiency, provenance and origin interpretation, conditional evidence applicability",
    "identity reservation history, historical lifecycle transitions and complete amendment verification",
    "review locators, issue and gap association interpretation",
    "historical source range, raw related reference and original register reconciliation",
)


HISTORICAL_CHECK = "pinned historical inventory, bytes, pin declaration and digest reconciliation"


def new_report():
    return {
        "status": "PASS",
        "implemented_checks": list(IMPLEMENTED),
        "deferred_checks": {"status": "NOT_IMPLEMENTED", "checks": list(DEFERRED)},
        "semantic_assessment": "OUTSIDE_DETERMINISTIC_SCOPE",
        "historical_verification": {"requested": False, "status": "NOT_RUN", "population": {}},
        "population": {},
        "diagnostics": [],
    }


def validate_standard(root):
    """Return exit code and deterministic report."""
    result = new_report()
    diagnostics = result["diagnostics"]
    try:
        paths = discover(root)
        artifacts = {}
        for path in paths:
            category = classify(path)
            if category is None:
                diagnostics.append(diagnostic("UNSUPPORTED_ARTIFACT", path, "",
                                              "JSON artifact has an unsupported location or name"))
                continue
            try:
                artifacts[path] = read_artifact(root, path, category)
            except json.JSONDecodeError as error:
                diagnostics.append(diagnostic("INVALID_JSON", path, "",
                    f"{error.msg} at line {error.lineno}, column {error.colno}"))
            except (ValueError, RecursionError, InvalidOperation) as error:
                diagnostics.append(diagnostic("INVALID_JSON", path, "", str(error)))
        issues, result["population"] = validate_artifacts(artifacts, paths)
        diagnostics.extend(issues)
    except OSError:
        result["status"] = "ERROR"
        diagnostics.append(diagnostic("INPUT_ACCESS", "audit/findings", "",
                                      "Cannot access repository inputs"))
        result["diagnostics"] = sorted_diagnostics(diagnostics)
        return 2, result
    except InputError as error:
        result["status"] = "ERROR"
        diagnostics.append(diagnostic("INPUT_ACCESS", error.path, "", str(error)))
        result["diagnostics"] = sorted_diagnostics(diagnostics)
        return 2, result
    result["diagnostics"] = sorted_diagnostics(diagnostics)
    if diagnostics:
        result["status"] = "FAIL"
        return 1, result
    return 0, result


def validate_repository(root, verify_history=False):
    code, result = validate_standard(root)
    if not verify_history:
        return code, result
    from historical import verify_history as check_history
    status, issues, population = check_history(root)
    result["implemented_checks"].append(HISTORICAL_CHECK)
    result["historical_verification"] = {
        "requested": True, "status": status, "population": population,
    }
    result["diagnostics"] = sorted_diagnostics(result["diagnostics"] + issues)
    code = max(code, {"VERIFIED": 0, "FAILED": 1, "ERROR": 2}[status])
    result["status"] = ("PASS", "FAIL", "ERROR")[code]
    return code, result


def escape_diagnostic_text(value):
    """Render diagnostic text as printable ASCII without JSON's outer quotes."""
    return json.dumps(value, ensure_ascii=True)[1:-1]


def print_human(result):
    print(f"Findings validation: {result['status']} (relationship integrity increment)")
    for name, count in result["population"].items():
        if isinstance(count, dict):
            print(name)
            for disposition, total in count.items():
                print(f"  {disposition}: {total}")
        else:
            print(f"{name}: {count}")
    history = result["historical_verification"]
    print(f"Historical preservation: {history['status']}")
    for name, count in history["population"].items():
        print(f"  {name}: {count}")
    print("Enabled checks:")
    for check in result["implemented_checks"]:
        print(f"  - {check}")
    print("Deferred checks (NOT_IMPLEMENTED):")
    for check in result["deferred_checks"]["checks"]:
        print(f"  - {check}")
    print("Semantic assessment: OUTSIDE_DETERMINISTIC_SCOPE")
    for item in result["diagnostics"]:
        path = escape_diagnostic_text(item["path"])
        pointer = escape_diagnostic_text(item["pointer"])
        message = escape_diagnostic_text(item["message"])
        print(f"{item['code']} {path}#{pointer}: {message}")


class InvocationError(Exception):
    pass


class ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise InvocationError(message)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--verify-history", action="store_true")
    parser.add_argument("--format", choices=("human", "json"), default="human")
    try:
        args = parser.parse_args(argv)
    except InvocationError:
        result = new_report()
        result["status"] = "ERROR"
        if "--verify-history" in argv:
            result["historical_verification"].update(requested=True, status="ERROR")
        result["diagnostics"].append(diagnostic("INVOCATION_ERROR", "", "",
                                               "Invalid arguments; use --help"))
        json_requested = "--format=json" in argv or any(
            left == "--format" and right == "json" for left, right in zip(argv, argv[1:]))
        if json_requested:
            print(json.dumps(result, sort_keys=True, ensure_ascii=True))
        else:
            print_human(result)
        return 2
    code, result = validate_repository(args.repo_root.absolute(), args.verify_history)
    if args.format == "json":
        print(json.dumps(result, sort_keys=True, ensure_ascii=True))
    else:
        print_human(result)
    return code


if __name__ == "__main__":
    sys.exit(main())
