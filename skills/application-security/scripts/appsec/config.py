"""Offline inspection of selected browser, token and crypto declarations."""

from __future__ import annotations

import base64
import json
import re
from datetime import datetime, timezone
from typing import Any

from .common import DuplicateKeyError, _unique_object, now_utc, result, safe_identifier


def inspect_cookies(config: Any) -> dict[str, Any]:
    errors: list[dict[str, str]] = []
    findings: list[dict[str, Any]] = []
    gaps: list[dict[str, str]] = []
    if not isinstance(config, dict) or config.get("schema_id") != "appsec.cookie-policy/v1":
        return result("INCOMPLETE", "Cookie configuration is missing or unsupported.", errors=[{"code": "unsupported_schema_id", "message": "Expected appsec.cookie-policy/v1."}], findings=[])
    context = config.get("context", {})
    cookies = config.get("cookies", [])
    if not isinstance(context, dict) or not isinstance(cookies, list):
        return result("INCOMPLETE", "Cookie configuration has invalid structure.", errors=[{"code": "invalid_structure", "message": "context must be an object and cookies an array."}], findings=[])
    if "https" not in context:
        gaps.append({"code": "https_context_unknown", "message": "Transport context is unknown; Secure behavior cannot be fully assessed."})
    for index, cookie in enumerate(cookies):
        if not isinstance(cookie, dict) or not isinstance(cookie.get("name"), str):
            errors.append({"code": "invalid_cookie", "pointer": f"/cookies/{index}", "message": "Cookie requires a name and structured attributes."})
            continue
        name = cookie["name"]
        secure = cookie.get("secure") is True
        httponly = cookie.get("http_only") is True
        same_site = str(cookie.get("same_site", "")).lower()
        reasons: list[str] = []
        if context.get("https") is True and not secure:
            reasons.append("Secure is not enabled for an HTTPS browser cookie")
        if context.get("https") is False and cookie.get("session") is True:
            reasons.append("session cookie is configured on a non-HTTPS context")
        if cookie.get("session") is True and not httponly and cookie.get("client_readable") is not True:
            reasons.append("session cookie is readable by script without a declared client-side use")
        if cookie.get("session") is True and cookie.get("client_readable") is True and not cookie.get("client_readable_reason", "").strip():
            gaps.append({"code": "client_readable_cookie_unjustified", "pointer": f"/cookies/{index}/client_readable_reason", "message": "Script-readable session cookie needs an explicit use/risk rationale."})
        if same_site not in ("strict", "lax", "none"):
            reasons.append("SameSite is missing or invalid")
        if same_site == "none" and not secure:
            reasons.append("SameSite=None requires Secure in current browser behavior")
        if name.startswith("__Host-") and (not secure or cookie.get("host_only") is not True or cookie.get("path") != "/" or cookie.get("domain")):
            reasons.append("__Host- prefix requirements are not met")
        if name.startswith("__Secure-") and not secure:
            reasons.append("__Secure- prefix requires Secure")
        if cookie.get("session") is True and not isinstance(cookie.get("absolute_lifetime_seconds"), int):
            gaps.append({"code": "session_lifetime_missing", "pointer": f"/cookies/{index}/absolute_lifetime_seconds", "message": "Cookie attributes do not establish server-side absolute session lifetime."})
        if reasons:
            findings.append({"id": f"COOKIE-{index + 1:03d}", "classification": "potential_risk", "confidence": "high", "cookie_name": name, "code": "cookie_policy_review", "issues": reasons})
    if errors:
        status = "INCOMPLETE"
    elif findings:
        status = "FAIL"
    elif gaps:
        status = "INCOMPLETE"
    else:
        status = "PASS"
    return result(status, "Declared cookie attributes were checked; emitted Set-Cookie behavior was not observed.", schema_id="appsec.cookie-policy/v1", errors=errors, gaps=gaps, findings=findings, limitations=["This checks declared attributes only; proxies, framework defaults, browser version, cookie scope, CSRF defenses, server-side rotation/revocation, and actual response headers require separate verification.", "HttpOnly is intentionally contextual for cookies explicitly marked client_readable; that choice needs a data-flow and XSS review."])


def _header_map(value: Any) -> dict[str, str]:
    if isinstance(value, dict):
        return {str(k).strip().lower(): str(v).strip() for k, v in value.items()}
    return {}


def inspect_headers(config: Any) -> dict[str, Any]:
    if not isinstance(config, dict) or config.get("schema_id") != "appsec.security-headers/v1":
        return result("INCOMPLETE", "Security-header configuration is missing or unsupported.", errors=[{"code": "unsupported_schema_id", "message": "Expected appsec.security-headers/v1."}], findings=[])
    context = config.get("context", {})
    headers = _header_map(config.get("headers"))
    profile = config.get("profile")
    if not isinstance(context, dict) or profile not in ("browser", "api", "static", "embedded", "mobile-backend"):
        return result("INCOMPLETE", "Header profile or context is missing.", errors=[{"code": "profile_or_context_invalid", "message": "Use a supported profile and explicit architecture context."}], findings=[])
    findings: list[dict[str, Any]] = []
    gaps: list[dict[str, str]] = []
    if profile == "browser":
        if context.get("https") is True and "strict-transport-security" not in headers:
            findings.append({"id": "HEADER-HSTS", "classification": "potential_risk", "confidence": "medium", "code": "missing_hsts", "message": "HTTPS browser profile has no declared HSTS header."})
        if "x-content-type-options" not in headers or headers.get("x-content-type-options", "").lower() != "nosniff":
            findings.append({"id": "HEADER-NOSNIFF", "classification": "potential_risk", "confidence": "medium", "code": "missing_or_weak_nosniff", "message": "Browser profile does not declare X-Content-Type-Options: nosniff."})
        if "content-security-policy" not in headers and "content-security-policy-report-only" not in headers:
            gaps.append({"code": "csp_not_declared", "message": "No CSP is declared; browser sink security needs independent review."})
        if context.get("embedded") is not True and not any(directive in headers.get("content-security-policy", "") for directive in ("frame-ancestors",)) and "x-frame-options" not in headers:
            findings.append({"id": "HEADER-FRAME", "classification": "potential_risk", "confidence": "medium", "code": "framing_policy_missing", "message": "No framing restriction is declared; confirm whether embedding is intentional."})
        if "referrer-policy" not in headers:
            gaps.append({"code": "referrer_policy_not_declared", "message": "Referrer policy is not declared; verify URL sensitivity and navigation flows."})
    if "strict-transport-security" in headers:
        value = headers["strict-transport-security"].lower()
        match = re.search(r"(?:^|;)\s*max-age\s*=\s*(\d+)", value)
        if context.get("https") is not True:
            findings.append({"id": "HEADER-HSTS-CONTEXT", "classification": "potential_risk", "confidence": "high", "code": "hsts_context_mismatch", "message": "HSTS is declared but HTTPS deployment context is not confirmed."})
        if not match or int(match.group(1)) == 0:
            findings.append({"id": "HEADER-HSTS-VALUE", "classification": "potential_risk", "confidence": "high", "code": "hsts_max_age_invalid", "message": "HSTS max-age is missing or zero."})
    if any("server" == key or "x-powered-by" == key for key in headers):
        gaps.append({"code": "implementation_disclosure", "message": "A product-identifying header is present; assess whether it adds useful attack information and whether removal is compatible."})
    status = "INCOMPLETE" if findings or gaps else "PASS"
    return result(status, "Declared headers were assessed against the selected profile; effective responses were not observed.", schema_id="appsec.security-headers/v1", profile=profile, findings=findings, gaps=gaps, limitations=["Header choices depend on browser use, embedding, cross-origin isolation, API semantics, CDN behavior and compatibility.", "CSP is not an XSS prevention substitute; CORS is not authorization. Verify effective responses and browser behavior."])


def inspect_csp(policy: Any, *, report_only: bool = False) -> dict[str, Any]:
    if not isinstance(policy, str) or not policy.strip():
        return result("INCOMPLETE", "CSP policy is empty or missing.", errors=[{"code": "csp_missing", "message": "Provide a concrete Content-Security-Policy value."}], findings=[])
    directives: dict[str, list[str]] = {}
    duplicate: list[str] = []
    for chunk in policy.split(";"):
        tokens = chunk.strip().split()
        if not tokens:
            continue
        name = tokens[0].lower()
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
            return result("INCOMPLETE", "CSP contains an invalid directive token.", errors=[{"code": "invalid_directive", "message": "Directive name is malformed; token content omitted."}], findings=[])
        if name in directives:
            duplicate.append(name)
        else:
            directives[name] = tokens[1:]
    findings: list[dict[str, Any]] = []
    gaps: list[dict[str, str]] = []
    for name in duplicate:
        findings.append({"id": f"CSP-DUP-{name}", "classification": "potential_risk", "confidence": "high", "code": "duplicate_directive", "directive": name, "message": "Duplicate CSP directives can cause operator confusion; verify browser-effective parsing."})
    fallback = directives.get("default-src", [])
    for name in ("script-src", "object-src", "base-uri", "frame-ancestors"):
        if name not in directives and not (name in ("script-src", "object-src", "base-uri") and fallback):
            gaps.append({"code": f"{name.replace('-', '_')}_not_explicit", "message": f"{name} has no explicit directive or applicable fallback."})
    for directive, sources in directives.items():
        source_set = {source.lower() for source in sources}
        unsafe = source_set.intersection({"'unsafe-inline'", "'unsafe-eval'"})
        if unsafe and directive in ("script-src", "script-src-elem", "style-src", "style-src-elem"):
            findings.append({"id": f"CSP-UNSAFE-{directive}", "classification": "potential_risk", "confidence": "high", "code": "unsafe_csp_source", "directive": directive, "issue_types": sorted(value.strip("'") for value in unsafe), "message": "CSP allows an unsafe script/style source token; determine necessity and bypass impact."})
        if "*" in source_set and directive in ("script-src", "script-src-elem", "object-src", "connect-src"):
            findings.append({"id": f"CSP-WILDCARD-{directive}", "classification": "potential_risk", "confidence": "medium", "code": "wildcard_source", "directive": directive, "message": "Wildcard source broadens the declared trust set; check exact destinations and redirect behavior."})
        if "data:" in source_set and directive in ("script-src", "script-src-elem"):
            findings.append({"id": f"CSP-DATA-{directive}", "classification": "potential_risk", "confidence": "high", "code": "data_script_source", "directive": directive, "message": "data: is permitted for script execution; verify whether it is avoidable."})
    if report_only:
        gaps.append({"code": "report_only_not_enforced", "message": "Report-Only CSP reports violations but does not enforce them."})
    directive_summary = {name: {"source_count": len(values), "contains_wildcard": "*" in values, "contains_nonce_or_hash": any(value.startswith(("'nonce-", "'sha256-", "'sha384-", "'sha512-")) for value in values)} for name, values in directives.items()}
    status = "INCOMPLETE" if findings or gaps else "PASS"
    return result(status, "CSP source tokens were inspected; browser behavior and bypass resistance were not tested.", schema_id="appsec.csp-analysis/v1", directives=directive_summary, findings=findings, gaps=gaps, limitations=["This parser checks a limited static subset and does not implement the browser CSP processing model, source-expression matching, script nonce/hash lifecycle, redirects, workers, or DOM sinks.", "A strong CSP is defense in depth and does not replace context-aware output encoding or safe DOM APIs.", "Nonce and hash values are intentionally omitted."])


def _decode_segment(segment: str) -> Any:
    if not re.fullmatch(r"[A-Za-z0-9_-]*", segment):
        raise ValueError
    padded = segment + "=" * (-len(segment) % 4)
    decoded = base64.urlsafe_b64decode(padded.encode("ascii"))
    return json.loads(decoded, object_pairs_hook=_unique_object)


def inspect_jwt(token: str) -> dict[str, Any]:
    if not token or len(token) > 1_000_000:
        return result("INCOMPLETE", "Token input is empty or exceeds the inspection limit.", errors=[{"code": "invalid_size", "message": "JWT input is unavailable or too large."}], signature_verified=False)
    parts = token.strip().split(".")
    if len(parts) == 5:
        return result("INCOMPLETE", "Compact JWE structure recognized; encrypted content was not inspected.", structure="JWE", segment_count=5, signature_verified=False, limitations=["No decryption, authentication-tag validation, issuer validation, or recipient validation was performed."])
    if len(parts) != 3:
        return result("INCOMPLETE", "Input does not have a compact JWS/JWT shape.", errors=[{"code": "invalid_segment_count", "message": "Expected three JWS segments or five JWE segments."}], signature_verified=False)
    try:
        header = _decode_segment(parts[0])
        claims = _decode_segment(parts[1])
        if not isinstance(header, dict) or not isinstance(claims, dict):
            raise ValueError
    except (ValueError, DuplicateKeyError, UnicodeDecodeError, json.JSONDecodeError, base64.binascii.Error, RecursionError):
        return result("INCOMPLETE", "JWT header or claims could not be decoded as JSON.", errors=[{"code": "malformed_token", "message": "JWT content was omitted."}], signature_verified=False)
    alg = header.get("alg") if isinstance(header.get("alg"), str) and re.fullmatch(r"[A-Za-z0-9._-]{1,32}", header.get("alg")) else None
    fields = {name: type(value).__name__ for name, value in claims.items() if isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9._:-]{1,64}", name)}
    for index, name in enumerate(k for k in claims if isinstance(k, str) and not re.fullmatch(r"[A-Za-z0-9._:-]{1,64}", k)):
        fields[f"other_claim_{index + 1}"] = type(claims[name]).__name__
    issues: list[dict[str, str]] = []
    if alg is None:
        issues.append({"code": "algorithm_missing", "message": "Header does not declare a string algorithm."})
    elif alg.lower() == "none":
        issues.append({"code": "algorithm_none", "message": "Unsecured JWT algorithm is declared."})
    if "crit" in header:
        issues.append({"code": "critical_header_requires_profile", "message": "Critical JOSE extensions require protocol-specific handling."})
    for claim in ("iss", "aud", "exp"):
        if claim not in claims:
            issues.append({"code": f"claim_{claim}_missing", "message": f"Expected claim {claim} is absent; profile applicability must be checked."})
    exp = claims.get("exp")
    expired: bool | None = None
    if isinstance(exp, (int, float)) and not isinstance(exp, bool):
        expired = exp <= datetime.now(timezone.utc).timestamp()
    if expired:
        issues.append({"code": "token_expired", "message": "Declared exp is in the past; clock policy and token profile still need verification."})
    header_names = sorted(str(k) for k in header if isinstance(k, str) and re.fullmatch(r"[A-Za-z0-9._:-]{1,64}", k))
    return result("INCOMPLETE", "JWT structure inspected without validating its signature or trusting its claims.", structure="JWS/JWT", header_algorithm=alg, header_parameter_names=header_names, claim_names_and_types=fields, exp_declared_expired=expired, structural_issues=issues, signature_verified=False, limitations=["Base64url decoding is not cryptographic verification. No signature, issuer, audience, key, algorithm allowlist, token purpose, revocation, or application authorization was validated.", "Claim values and token bytes are intentionally not emitted; malformed claim names and algorithm text are omitted."])


def inspect_crypto(config: Any) -> dict[str, Any]:
    if not isinstance(config, dict) or config.get("schema_id") != "appsec.crypto-config/v1":
        return result("INCOMPLETE", "Cryptographic configuration is missing or unsupported.", errors=[{"code": "unsupported_schema_id", "message": "Expected appsec.crypto-config/v1."}], findings=[])
    operations = config.get("operations")
    if not isinstance(operations, list) or not operations:
        return result("INCOMPLETE", "No cryptographic operations are declared.", errors=[{"code": "operations_missing", "message": "Declare each production cryptographic operation and its context."}], findings=[])
    findings: list[dict[str, Any]] = []
    gaps: list[dict[str, str]] = []
    forbidden = {"md5", "md4", "sha1", "des", "3des", "tripledes", "rc4", "arcfour", "ecb", "rsa-1024"}
    for index, operation in enumerate(operations):
        if not isinstance(operation, dict):
            gaps.append({"code": "invalid_operation", "pointer": f"/operations/{index}", "message": "Operation must be an object."})
            continue
        operation_id = safe_identifier(operation.get("id"), limit=128) if isinstance(operation.get("id"), str) else f"OP-{index + 1}"
        algorithm = str(operation.get("algorithm", "")).lower().replace("_", "-")
        if not algorithm:
            gaps.append({"code": "algorithm_unspecified", "pointer": f"/operations/{index}/algorithm", "message": "Algorithm is not declared."})
        if algorithm in forbidden or any(algorithm.startswith(item + "-") for item in ("des", "rc4")):
            findings.append({"id": f"CRYPTO-{index + 1:03d}", "classification": "potential_risk", "confidence": "high", "operation_id": operation_id, "code": "obsolete_algorithm", "message": "Declared algorithm is obsolete or unsuitable for new security-sensitive use; assess protocol and migration context."})
        if operation.get("custom_implementation") is True:
            findings.append({"id": f"CRYPTO-CUSTOM-{index + 1:03d}", "classification": "potential_risk", "confidence": "high", "operation_id": operation_id, "code": "custom_cryptography", "message": "Custom cryptographic implementation is declared; replace with a vetted library or isolate as a non-production experiment."})
        if operation.get("random_source", "").lower() not in ("os-csprng", "system-csprng", "platform-csprng", "hsm-csprng", "not-applicable"):
            findings.append({"id": f"CRYPTO-RNG-{index + 1:03d}", "classification": "potential_risk", "confidence": "medium", "operation_id": operation_id, "code": "randomness_source_unverified", "message": "Randomness source is missing or not declared as a platform CSPRNG."})
        if operation.get("integrity_required") is True and operation.get("authenticated_encryption") is not True and operation.get("operation_type") == "encryption":
            findings.append({"id": f"CRYPTO-AEAD-{index + 1:03d}", "classification": "potential_risk", "confidence": "high", "operation_id": operation_id, "code": "integrity_without_authenticated_encryption", "message": "Integrity is required but authenticated encryption is not declared."})
        if operation.get("operation_type") == "password_hash":
            for required in ("parameters", "parameter_basis", "benchmark_evidence", "concurrency_budget"):
                if not operation.get(required):
                    gaps.append({"code": f"password_hash_{required}_missing", "pointer": f"/operations/{index}/{required}", "message": f"Password-hash {required} needs context-specific evidence; no universal cost is inferred."})
        key = operation.get("key_management")
        if operation.get("operation_type") in ("encryption", "signature", "mac", "token") and (not isinstance(key, dict) or any(not key.get(k) for k in ("owner", "purpose", "storage_boundary", "rotation_or_expiry", "compromise_procedure"))):
            gaps.append({"code": "key_lifecycle_incomplete", "pointer": f"/operations/{index}/key_management", "message": "Key owner, purpose, protection boundary, lifecycle or compromise handling is missing."})
    status = "INCOMPLETE" if findings or gaps else "PASS"
    return result(status, "Declarative cryptography metadata was checked; implementations and runtime key use were not inspected.", schema_id="appsec.crypto-config/v1", findings=findings, gaps=gaps, limitations=["This deterministic check uses a short legacy-algorithm denylist and field-presence rules, not a cryptographic proof or regulatory profile.", "Algorithm names and parameter values are context-dependent; select them from current protocol/platform guidance and verify library behavior, nonce uniqueness, key custody and deployment configuration independently."])
