"""Maintain a structured three-gate review with evidence-backed findings."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from common import ToolError, emit_json, optional_module
from media_tool import analyze


GATES = [
    {"id": "assets", "name": "Gate 1 — Assets", "status": "not-reviewed", "evidence": [], "reviewed_by": None, "automated_checks": [], "human_checks": []},
    {"id": "composition", "name": "Gate 2 — Composition", "status": "not-reviewed", "evidence": [], "reviewed_by": None, "automated_checks": [], "human_checks": []},
    {"id": "final", "name": "Gate 3 — Final render", "status": "not-reviewed", "evidence": [], "reviewed_by": None, "automated_checks": [], "human_checks": []},
]


def _atomic_write(path: Path, report: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
        temp = Path(stream.name)
    temp.replace(path)


def _read(path: Path) -> dict[str, Any]:
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ToolError(f"cannot read audit report {path}: {exc}") from exc
    if report.get("schema") != "motion-graphics.audit-report.v1":
        raise ToolError("file is not a motion-graphics.audit-report.v1 report")
    return report


def _tool_version(program: str) -> dict[str, Any]:
    path = shutil.which(program)
    if not path:
        return {"name": program, "available": False}
    result = subprocess.run([path, "-version"], capture_output=True, text=True)
    return {"name": program, "path": path, "version": (result.stdout or result.stderr).splitlines()[0] if result.returncode == 0 else "unknown"}


def create(output: Path, brief: str, project: str | None, render: Path | None) -> dict[str, Any]:
    if not brief.strip():
        raise ToolError("brief must be a concise description of intent and delivery requirements")
    report: dict[str, Any] = {"schema": "motion-graphics.audit-report.v1", "project": project, "render": str(render) if render else None,
                              "brief": brief, "created_at": dt.datetime.now(dt.timezone.utc).isoformat(), "tools": [_tool_version("ffmpeg"), _tool_version("ffprobe")],
                              "gates": json.loads(json.dumps(GATES)), "findings": [], "limitations": ["A created report does not mean any gate has passed.", "Human visual and audio review must be recorded separately from automated checks."]}
    if render:
        result = analyze(render)
        report["gates"][2]["status"] = "in-progress"
        report["gates"][2]["automated_checks"].extend(["probe streams", "scene cut candidates", "black/freeze candidates", "frame cadence repeats", "sampled luma/palette"])
        for interval in result["black_and_freeze_detection"]["black_intervals"]:
            report["findings"].append({"id": f"candidate-{len(report['findings']) + 1:04d}", "gate": "final", "severity": "note", "analysis_kind": "heuristic",
                                       "timestamp_seconds": interval["start_seconds"], "frame": None, "asset": str(render),
                                       "evidence": f"FFmpeg blackdetect reported {interval['duration_seconds']:.3f}s of near-black from {interval['start_seconds']:.3f}s to {interval['end_seconds']:.3f}s.",
                                       "confidence": 0.45, "cause_likely": "intentional fade/cut, dark shot, or unintended blank interval; context is unknown",
                                       "recommendation": "Review the corresponding rendered frames and classify against the brief before changing the edit.", "status": "open"})
        for interval in result["black_and_freeze_detection"]["low_change_intervals"]:
            report["findings"].append({"id": f"candidate-{len(report['findings']) + 1:04d}", "gate": "final", "severity": "note", "analysis_kind": "heuristic",
                                       "timestamp_seconds": interval["start_seconds"], "frame": None, "asset": str(render),
                                       "evidence": f"FFmpeg freezedetect reported {interval['duration_seconds']:.3f}s of low frame difference from {interval['start_seconds']:.3f}s to {interval['end_seconds']:.3f}s.",
                                       "confidence": 0.4, "cause_likely": "intentional still/hold, near-static shot, or unintended freeze; detector cannot decide intent",
                                       "recommendation": "Review the interval in sequence and inspect whether camera, texture, audio, or narrative intentionally holds.", "status": "open"})
        repeats = result["cadence"]
        if repeats.get("adjacent_exact_duplicates", 0):
            report["findings"].append({"id": f"candidate-{len(report['findings']) + 1:04d}", "gate": "final", "severity": "note", "analysis_kind": "measured",
                                       "timestamp_seconds": None, "frame": None, "asset": str(render),
                                       "evidence": f"FFmpeg framemd5 found {repeats['adjacent_exact_duplicates']} adjacent exact duplicate frames among {repeats['decoded_frames']} decoded frames ({repeats['duplicate_fraction']:.1%}).",
                                       "confidence": 0.95, "cause_likely": "intentional cadence hold, posterization, still frame, or accidental duplicated output frame",
                                       "recommendation": "Inspect timestamps and intended delivery cadence; an exact duplicate is a measurement, not an error by itself.", "status": "open"})
        report["limitations"].extend(result.get("review_guidance", "" ) for _ in [0])
    _atomic_write(output, report)
    return report


def update_gate(path: Path, gate_id: str, status: str, evidence: list[str], reviewer: str | None) -> dict[str, Any]:
    report = _read(path)
    gate = next((g for g in report["gates"] if g["id"] == gate_id), None)
    if not gate:
        raise ToolError(f"unknown gate {gate_id!r}; choose assets, composition, or final")
    if status == "passed" and not evidence:
        raise ToolError("a gate cannot be marked passed without concrete evidence paths or measurements")
    unresolved = [f["id"] for f in report["findings"] if f["gate"] == gate_id and f["severity"] in {"blocker", "major"} and f["status"] in {"open", "fixed"}]
    if status == "passed" and unresolved:
        raise ToolError(f"gate cannot pass while blocker/major findings remain open or unverified: {', '.join(unresolved)}")
    gate["status"] = status
    gate["evidence"] = list(dict.fromkeys(gate["evidence"] + evidence))
    if reviewer:
        gate["reviewed_by"] = reviewer
    _atomic_write(path, report)
    return report


def add_finding(path: Path, gate: str, severity: str, kind: str, evidence: str, cause: str, recommendation: str,
                timestamp: float | None, frame: int | None, asset: str | None, confidence: float, status: str) -> dict[str, Any]:
    report = _read(path)
    if not any(g["id"] == gate for g in report["gates"]):
        raise ToolError("gate must be assets, composition, or final")
    if not evidence.strip() or not cause.strip() or not recommendation.strip():
        raise ToolError("evidence, likely cause, and recommendation are required")
    if (timestamp is not None and timestamp < 0) or (frame is not None and frame < 0) or not 0 <= confidence <= 1:
        raise ToolError("timestamp/frame must be non-negative and confidence 0..1")
    finding = {"id": f"finding-{len(report['findings']) + 1:04d}", "gate": gate, "severity": severity, "analysis_kind": kind,
               "timestamp_seconds": timestamp, "frame": frame, "asset": asset, "evidence": evidence,
               "confidence": confidence, "cause_likely": cause, "recommendation": recommendation, "status": status}
    report["findings"].append(finding)
    _atomic_write(path, report)
    return finding


def set_finding_status(path: Path, finding_id: str, status: str) -> dict[str, Any]:
    report = _read(path)
    finding = next((f for f in report["findings"] if f["id"] == finding_id), None)
    if not finding:
        raise ToolError(f"finding {finding_id!r} not found")
    finding["status"] = status
    _atomic_write(path, report)
    return finding


def validate(report: dict[str, Any]) -> list[str]:
    errors = []
    if report.get("schema") != "motion-graphics.audit-report.v1": errors.append("schema value is incorrect")
    if not isinstance(report.get("brief"), str): errors.append("brief must be a string")
    gates = report.get("gates")
    if not isinstance(gates, list) or {g.get("id") for g in gates if isinstance(g, dict)} != {"assets", "composition", "final"}:
        errors.append("gates must contain assets, composition, and final exactly once")
    allowed_severity = {"blocker", "major", "minor", "note"}
    allowed_kind = {"deterministic", "measured", "heuristic", "visual-judgment", "interpretation"}
    for index, finding in enumerate(report.get("findings", [])):
        for required in ("id", "gate", "severity", "analysis_kind", "evidence", "cause_likely", "recommendation", "status"):
            if required not in finding: errors.append(f"findings[{index}] missing {required}")
        if finding.get("severity") not in allowed_severity: errors.append(f"findings[{index}] invalid severity")
        if finding.get("analysis_kind") not in allowed_kind: errors.append(f"findings[{index}] invalid analysis_kind")
        if finding.get("gate") not in {"assets", "composition", "final"}: errors.append(f"findings[{index}] invalid gate")
    return errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create and maintain evidence-backed three-gate audit reports")
    sub = parser.add_subparsers(dest="command", required=True)
    create_p = sub.add_parser("create", help="create a blank report or seed Gate 3 with automated media evidence")
    create_p.add_argument("output"); create_p.add_argument("--brief", required=True); create_p.add_argument("--project"); create_p.add_argument("--render")
    def do_create(a):
        report = create(Path(a.output), a.brief, a.project, Path(a.render) if a.render else None)
        print(json.dumps({"report": a.output, "gate_status": {g["id"]: g["status"] for g in report["gates"]}, "candidate_findings": len(report["findings"])}, ensure_ascii=False, indent=2))
        return 0
    create_p.set_defaults(func=do_create)
    gate_p = sub.add_parser("gate", help="record a gate status and evidence")
    gate_p.add_argument("report"); gate_p.add_argument("gate", choices=["assets", "composition", "final"]); gate_p.add_argument("status", choices=["not-reviewed", "in-progress", "passed", "blocked"]); gate_p.add_argument("--evidence", action="append", default=[]); gate_p.add_argument("--reviewed-by")
    gate_p.set_defaults(func=lambda a: (update_gate(Path(a.report), a.gate, a.status, a.evidence, a.reviewed_by), 0)[1])
    find_p = sub.add_parser("finding", help="record a concrete issue or accepted observation")
    find_p.add_argument("report"); find_p.add_argument("--gate", choices=["assets", "composition", "final"], required=True); find_p.add_argument("--severity", choices=["blocker", "major", "minor", "note"], required=True); find_p.add_argument("--kind", choices=["deterministic", "measured", "heuristic", "visual-judgment", "interpretation"], required=True)
    find_p.add_argument("--evidence", required=True); find_p.add_argument("--cause", required=True); find_p.add_argument("--recommendation", required=True); find_p.add_argument("--timestamp", type=float); find_p.add_argument("--frame", type=int); find_p.add_argument("--asset"); find_p.add_argument("--confidence", type=float, default=0.8); find_p.add_argument("--status", choices=["open", "accepted", "fixed", "retested"], default="open")
    find_p.set_defaults(func=lambda a: (emit_json(add_finding(Path(a.report), a.gate, a.severity, a.kind, a.evidence, a.cause, a.recommendation, a.timestamp, a.frame, a.asset, a.confidence, a.status)), 0)[1])
    status = sub.add_parser("finding-status", help="update an existing finding")
    status.add_argument("report"); status.add_argument("finding_id"); status.add_argument("status", choices=["open", "accepted", "fixed", "retested"])
    status.set_defaults(func=lambda a: (emit_json(set_finding_status(Path(a.report), a.finding_id, a.status)), 0)[1])
    valid = sub.add_parser("validate", help="validate report structure and evidence fields")
    valid.add_argument("report"); valid.add_argument("--out")
    def do_validate(a):
        report = _read(Path(a.report)); errors = validate(report); emit_json({"valid": not errors, "finding_count": len(report["findings"]), "errors": errors}, a.out); return 0 if not errors else 1
    valid.set_defaults(func=do_validate)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = args.func(args)
    return result if isinstance(result, int) else 0


if __name__ == "__main__":
    from common import finish_cli
    raise SystemExit(finish_cli(main))
