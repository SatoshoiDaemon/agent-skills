"""Unified offline CLI for the application-security skill."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import authorization, assessment, config, secrets, supplychain, threats
from .common import BASE, InputError, error_result, emit, read_bytes, read_json, result
from .schema import validate


class StructuredParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        del message
        emit(error_result("Invalid command-line arguments.", code="invalid_cli_arguments"), 2)
        raise SystemExit(2)


def _input_json(path: str) -> tuple[Any | None, dict[str, Any] | None]:
    try:
        return read_json(path), None
    except InputError as exc:
        return None, error_result(str(exc))


def _schema_result(instance: Any, schema_name: str, command: str) -> dict[str, Any] | None:
    try:
        schema_path = BASE / "assets" / "schemas" / schema_name
        errors = validate(instance, schema_path)
    except RuntimeError as exc:
        return result("INCOMPLETE", "Bundled schema could not be loaded.", errors=[{"code": "bundled_schema_error", "message": str(exc)}])
    if errors:
        return result("INCOMPLETE", f"{command} input does not satisfy its local schema.", errors=errors)
    return None


def _parser() -> StructuredParser:
    parser = StructuredParser(prog="appsec", description="Offline application-security analysis tools.")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=StructuredParser)

    requirements = commands.add_parser("requirements", help="validate the normalized requirements catalog")
    req_sub = requirements.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    req_validate = req_sub.add_parser("validate")
    req_validate.add_argument("--input", default=str(BASE / "assets/requirements/requirements.json"))

    threats_cmd = commands.add_parser("threats", help="validate and render normalized threat models")
    threat_sub = threats_cmd.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    threat_validate = threat_sub.add_parser("validate")
    threat_validate.add_argument("--input", required=True)
    threat_validate.add_argument("--render", action="store_true")

    authz = commands.add_parser("authorization", help="analyze a declarative authorization model")
    authz_sub = authz.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    authz_analyze = authz_sub.add_parser("analyze")
    authz_analyze.add_argument("--input", required=True)
    authz_analyze.add_argument("--no-generate-cases", action="store_true")

    cookies = commands.add_parser("cookies", help="check declared cookie attributes")
    cookie_sub = cookies.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    cookie_check = cookie_sub.add_parser("check")
    cookie_check.add_argument("--input", required=True)

    headers = commands.add_parser("headers", help="analyze security headers for a declared profile")
    header_sub = headers.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    header_check = header_sub.add_parser("check")
    header_check.add_argument("--input", required=True)

    csp = commands.add_parser("csp", help="inspect a declared CSP policy")
    csp_sub = csp.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    csp_check = csp_sub.add_parser("check")
    csp_check.add_argument("--input", required=True)

    jwt = commands.add_parser("jwt", help="inspect compact JWT structure without validating it")
    jwt_sub = jwt.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    jwt_inspect = jwt_sub.add_parser("inspect")
    jwt_inspect.add_argument("--input", required=True, help="token file path or - for standard input; token is never printed")

    crypto = commands.add_parser("crypto", help="check declarative cryptographic configuration")
    crypto_sub = crypto.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    crypto_validate = crypto_sub.add_parser("validate")
    crypto_validate.add_argument("--input", required=True)

    secret = commands.add_parser("secrets", help="run a redacted local heuristic scan")
    secret_sub = secret.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    secret_scan = secret_sub.add_parser("scan")
    secret_scan.add_argument("--path", required=True)

    deps = commands.add_parser("dependencies", help="inventory explicitly supported lockfile formats")
    deps_sub = deps.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    deps_inspect = deps_sub.add_parser("inspect")
    deps_inspect.add_argument("--input", required=True)

    sarif = commands.add_parser("sarif", help="normalize SARIF without trusting its messages")
    sarif_sub = sarif.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    sarif_normalize = sarif_sub.add_parser("normalize")
    sarif_normalize.add_argument("--input", required=True)

    coverage = commands.add_parser("asvs", help="validate declared, versioned ASVS coverage")
    coverage_sub = coverage.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    coverage_validate = coverage_sub.add_parser("coverage")
    coverage_validate.add_argument("--input", required=True)

    gate = commands.add_parser("gate", help="evaluate an appsec.assessment/v1 security gate")
    gate_sub = gate.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    gate_eval = gate_sub.add_parser("evaluate")
    gate_eval.add_argument("--input", required=True)

    exceptions = commands.add_parser("exceptions", help="validate exception structure and lifecycle")
    exc_sub = exceptions.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    exc_check = exc_sub.add_parser("check")
    exc_check.add_argument("--input", required=True)

    audit = commands.add_parser("audit", help="compare normalized audit assessments")
    audit_sub = audit.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    audit_compare = audit_sub.add_parser("compare")
    audit_compare.add_argument("--before", required=True)
    audit_compare.add_argument("--after", required=True)

    risks = commands.add_parser("risks", help="review residual-risk records")
    risk_sub = risks.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    risk_assess = risk_sub.add_parser("assess")
    risk_assess.add_argument("--input", required=True)

    findings = commands.add_parser("findings", help="validate normalized finding records")
    finding_sub = findings.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    finding_validate = finding_sub.add_parser("validate")
    finding_validate.add_argument("--input", required=True)

    catalog = commands.add_parser("catalog", help="search local vulnerability, pattern and tool catalogs")
    catalog_sub = catalog.add_subparsers(dest="action", required=True, parser_class=StructuredParser)
    catalog_search = catalog_sub.add_parser("search")
    catalog_search.add_argument("--catalog", choices=("vulnerabilities", "patterns", "tools"), required=True)
    catalog_search.add_argument("--query", required=True)
    return parser


def _run(args: argparse.Namespace) -> dict[str, Any]:
    command = args.command
    if command == "requirements":
        data, error = _input_json(args.input)
        return error or assessment.validate_requirements(data)
    if command == "threats":
        data, error = _input_json(args.input)
        if error:
            return error
        checked = threats.validate_model(data)
        if args.render and checked.get("validation") == "valid" and isinstance(data, dict):
            checked["artifacts"] = {"mermaid_dfd": threats.render_diagram(data), "traceability_matrix_markdown": threats.render_traceability_matrix(data)}
        status = "INCOMPLETE" if checked.get("validation") == "invalid" or checked.get("coverage_gaps") else "PASS"
        return result(status, "Threat-model structure and declared coverage were checked; completeness is not proven.", **checked)
    if command == "authorization":
        data, error = _input_json(args.input)
        if error:
            return error
        schema_error = _schema_result(data, "authorization-policy.schema.json", "Authorization")
        if schema_error:
            return schema_error
        return authorization.analyze(data, generate_cases=not args.no_generate_cases)
    if command == "cookies":
        data, error = _input_json(args.input)
        if error:
            return error
        schema_error = _schema_result(data, "cookie-policy.schema.json", "Cookie")
        return schema_error or config.inspect_cookies(data)
    if command == "headers":
        data, error = _input_json(args.input)
        if error:
            return error
        schema_error = _schema_result(data, "security-headers.schema.json", "Security headers")
        return schema_error or config.inspect_headers(data)
    if command == "csp":
        data, error = _input_json(args.input)
        if error:
            return error
        if not isinstance(data, dict) or data.get("schema_id") != "appsec.csp-config/v1":
            return result("INCOMPLETE", "CSP input format is missing or unsupported.", errors=[{"code": "unsupported_schema_id", "message": "Expected appsec.csp-config/v1."}])
        schema_error = _schema_result(data, "csp-config.schema.json", "CSP")
        if schema_error:
            return schema_error
        return config.inspect_csp(data.get("policy"), report_only=data.get("report_only") is True)
    if command == "jwt":
        try:
            token = read_bytes(args.input, limit=1_000_000).decode("ascii").strip()
        except (InputError, UnicodeDecodeError) as exc:
            return error_result(str(exc) if isinstance(exc, InputError) else "Token input is not ASCII; contents omitted.")
        return config.inspect_jwt(token)
    if command == "crypto":
        data, error = _input_json(args.input)
        if error:
            return error
        schema_error = _schema_result(data, "crypto-config.schema.json", "Cryptographic configuration")
        return schema_error or config.inspect_crypto(data)
    if command == "secrets":
        return secrets.scan(args.path)
    if command == "dependencies":
        try:
            return supplychain.inspect_dependencies(args.input)
        except InputError as exc:
            return error_result(str(exc))
    if command == "sarif":
        try:
            return supplychain.normalize_sarif(args.input)
        except InputError as exc:
            return error_result(str(exc))
    if command == "asvs":
        data, error = _input_json(args.input)
        if error:
            return error
        schema_error = _schema_result(data, "asvs-coverage.schema.json", "ASVS coverage")
        return schema_error or assessment.validate_asvs_coverage(data)
    if command == "gate":
        data, error = _input_json(args.input)
        if error:
            return error
        evidence_root = Path.cwd() if args.input == "-" else Path(args.input).resolve().parent
        return assessment.evaluate_gate(data, source_root=evidence_root)
    if command == "exceptions":
        data, error = _input_json(args.input)
        return error or assessment.check_exceptions(data)
    if command == "audit":
        before, before_error = _input_json(args.before)
        after, after_error = _input_json(args.after)
        return before_error or after_error or assessment.compare_assessments(before, after)
    if command == "risks":
        data, error = _input_json(args.input)
        return error or assessment.assess_residual_risks(data)
    if command == "findings":
        data, error = _input_json(args.input)
        if error:
            return error
        rows = data if isinstance(data, list) else [data]
        if not rows or rows == [None]:
            return result("INCOMPLETE", "No normalized findings were supplied.", finding_count=0, errors=[{"code": "findings_empty", "message": "An empty finding set is not evidence that no vulnerabilities exist."}])
        errors = []
        for index, row in enumerate(rows):
            for item in validate(row, BASE / "assets/schemas/finding.schema.json"):
                errors.append({"code": item["code"], "pointer": f"/{index}{item['pointer']}", "message": item["message"]})
        return result("INCOMPLETE" if errors else "PASS", "Finding shape and evidence fields were checked; claim truth was not assessed.", finding_count=len(rows), errors=errors, limitations=["Schema validity does not confirm or refute vulnerability claims, severity, confidence or evidence authenticity."])
    if command == "catalog":
        catalog_file = {"vulnerabilities": "vulnerability-catalog/catalog.json", "patterns": "patterns/catalog.json", "tools": "tool-catalog/catalog.json"}[args.catalog]
        try:
            data = json.loads((BASE / "assets" / catalog_file).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return result("INCOMPLETE", "Requested catalog is unavailable or invalid.", errors=[{"code": "catalog_unavailable", "message": "Local catalog could not be loaded."}], results=[])
        query = args.query.casefold()
        rows = data.get("entries", []) if isinstance(data, dict) else []
        matches = [row for row in rows if query in json.dumps(row, ensure_ascii=False).casefold()]
        return result("PASS", "Local catalog search completed.", catalog=args.catalog, match_count=len(matches), results=matches[:100], truncated=len(matches) > 100, limitations=["Search covers only the locally bundled original summaries and metadata; it does not query upstream sources."])
    return result("INCOMPLETE", "Command is not implemented.", errors=[{"code": "unsupported_command", "message": "No handler is registered for this command."}])


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    try:
        args = parser.parse_args(argv)
        payload = _run(args)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2
    except InputError as exc:
        payload = error_result(str(exc))
    except Exception:
        # Do not expose stack traces, paths, input values, or runtime internals.
        payload = result("INCOMPLETE", "Internal analysis error; input values were not emitted.", errors=[{"code": "internal_error", "message": "The command failed safely; rerun with a sanitized local fixture and report the tool version."}])
        return emit(payload, 4)
    return emit(payload)


if __name__ == "__main__":
    raise SystemExit(main())
