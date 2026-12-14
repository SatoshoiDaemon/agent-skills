"""Easing mathematics and a small engine-neutral, frame-addressed timeline validator."""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable

from common import ROOT, ToolError, emit_json


# The first six are preserved from documentary-collage-motion and are style presets,
# not universal animation rules. Control points are CSS cubic Bézier (x1,y1,x2,y2).
EASINGS: dict[str, dict[str, Any]] = {
    "EXPO_OUT_SNAP": {"kind": "cubic-bezier", "points": [0.12, 0.88, 0.16, 1.0], "origin": "documentary-collage-motion"},
    "WHIP_BELL_INOUT": {"kind": "cubic-bezier", "points": [0.76, 0.0, 0.24, 1.0], "origin": "documentary-collage-motion"},
    "ANTICIPATE_EXIT_IN": {"kind": "cubic-bezier", "points": [0.7, 0.0, 0.9, 0.2], "origin": "documentary-collage-motion"},
    "BACK_OVERSHOOT_POP": {"kind": "cubic-bezier", "points": [0.18, 1.28, 0.32, 1.0], "origin": "documentary-collage-motion"},
    "SMOOTH_PAN_SINE": {"kind": "cubic-bezier", "points": [0.42, 0.0, 0.18, 1.0], "origin": "documentary-collage-motion"},
    "NEVER_DEAD_DRIFT": {"kind": "cubic-bezier", "points": [0.0, 0.0, 1.0, 1.0], "origin": "documentary-collage-motion"},
    "linear": {"kind": "cubic-bezier", "points": [0.0, 0.0, 1.0, 1.0], "origin": "CSS Easing Functions"},
    "ease-in": {"kind": "cubic-bezier", "points": [0.42, 0.0, 1.0, 1.0], "origin": "CSS Easing Functions"},
    "ease-out": {"kind": "cubic-bezier", "points": [0.0, 0.0, 0.58, 1.0], "origin": "CSS Easing Functions"},
    "ease-in-out": {"kind": "cubic-bezier", "points": [0.42, 0.0, 0.58, 1.0], "origin": "CSS Easing Functions"},
    "sine-in-out": {"kind": "formula", "formula": "sine-in-out", "origin": "common motion preset"},
    "steps-1": {"kind": "steps", "count": 1, "position": "end", "origin": "CSS Easing Functions"},
}


def _bezier(t: float, a: float, b: float) -> float:
    return 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t * t * b + t**3


def cubic_bezier_progress(x: float, points: list[float]) -> float:
    """Evaluate CSS cubic Bézier timing by solving x(t)=progress, then y(t).

    x controls must be in [0,1]. y controls may be outside that range to express
    anticipation or overshoot. This function is deterministic and does not clamp y.
    """
    if not 0 <= x <= 1:
        raise ValueError("progress must be between 0 and 1")
    x1, y1, x2, y2 = points
    if not (0 <= x1 <= 1 and 0 <= x2 <= 1):
        raise ValueError("cubic Bézier x control points must be between 0 and 1")
    low, high = 0.0, 1.0
    for _ in range(55):
        mid = (low + high) / 2
        if _bezier(mid, x1, x2) < x:
            low = mid
        else:
            high = mid
    return _bezier((low + high) / 2, y1, y2)


def evaluate(name: str, progress: float) -> float:
    if name not in EASINGS:
        raise ValueError(f"unknown easing {name!r}; choose one of {', '.join(EASINGS)}")
    if not math.isfinite(progress) or not 0 <= progress <= 1:
        raise ValueError("progress must be a finite number between 0 and 1")
    item = EASINGS[name]
    if item["kind"] == "cubic-bezier":
        return cubic_bezier_progress(progress, item["points"])
    if item["kind"] == "formula":
        return (1 - math.cos(math.pi * progress)) / 2
    count = item["count"]
    # CSS steps(..., end), with an exact final endpoint.
    return 1.0 if progress == 1 else math.floor(progress * count) / count


def easing_samples(name: str, samples: int = 101) -> list[dict[str, float]]:
    if samples < 3 or samples > 10001:
        raise ValueError("samples must be between 3 and 10001")
    points = [i / (samples - 1) for i in range(samples)]
    values = [evaluate(name, t) for t in points]
    dt = 1 / (samples - 1)
    result = []
    for i, (t, value) in enumerate(zip(points, values)):
        if i == 0:
            velocity = (values[1] - value) / dt
            acceleration = (values[2] - 2 * values[1] + value) / dt**2
        elif i == samples - 1:
            velocity = (value - values[i - 1]) / dt
            acceleration = (value - 2 * values[i - 1] + values[i - 2]) / dt**2
        else:
            velocity = (values[i + 1] - values[i - 1]) / (2 * dt)
            acceleration = (values[i + 1] - 2 * value + values[i - 1]) / dt**2
        result.append({"progress": t, "value": value, "velocity": velocity, "acceleration": acceleration})
    return result


def _svg_plot(name: str, rows: list[dict[str, float]], width: int = 720, height: int = 480) -> str:
    margin_x = 42
    top = 48
    section_height = 136
    plots = []
    for index, (key, label, color) in enumerate([
        ("value", "PROGRESS", "#38bdf8"),
        ("velocity", "VELOCITY · NORMALIZED / PROGRESS", "#a78bfa"),
        ("acceleration", "ACCELERATION · FINITE DIFFERENCE", "#f59e0b"),
    ]):
        y_top = top + index * section_height
        plot_top, plot_bottom = y_top + 18, y_top + section_height - 20
        values = [r[key] for r in rows]
        lo, hi = min(values), max(values)
        if index == 0:
            lo, hi = min(0.0, lo), max(1.0, hi)
        if hi - lo < 1e-9:
            hi = lo + 1
        coords = []
        for row in rows:
            x = margin_x + row["progress"] * (width - 2 * margin_x)
            y = plot_bottom - (row[key] - lo) / (hi - lo) * (plot_bottom - plot_top)
            coords.append(f"{x:.2f},{y:.2f}")
        plots.append(f'<path d="M{margin_x} {plot_bottom}H{width-margin_x} M{margin_x} {plot_top}V{plot_bottom}" fill="none" stroke="#475569" stroke-width="1"/><polyline points="{" ".join(coords)}" fill="none" stroke="{color}" stroke-width="2.5"/><text x="{margin_x}" y="{y_top+12}" fill="{color}" font-family="sans-serif" font-size="11">{label} · {lo:.3g} to {hi:.3g}</text>')
    escaped = name.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Easing curve {escaped}">'
            f'<rect width="100%" height="100%" fill="#10151d"/><text x="{margin_x}" y="24" fill="#f8fafc" font-family="sans-serif">{escaped} · normalized time</text>'
            f'{"".join(plots)}</svg>\n')


def _cmd_convert(args: argparse.Namespace) -> int:
    try:
        rate = Fraction(args.fps)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("--fps must be a positive rational such as 24000/1001 or 24") from exc
    if not 0 < rate <= 240:
        raise ValueError("--fps must be greater than 0 and no more than 240")
    if args.frame is not None:
        if args.frame < 0:
            raise ValueError("frame index must be non-negative")
        timestamp = Fraction(args.frame, 1) / rate
        payload = {"frame_index": args.frame, "timestamp_seconds": float(timestamp), "timestamp_rational": f"{timestamp.numerator}/{timestamp.denominator}",
                   "fps": f"{rate.numerator}/{rate.denominator}", "timebase_rule": "frame / fps"}
    else:
        if args.seconds < 0 or not math.isfinite(args.seconds):
            raise ValueError("timestamp seconds must be a finite non-negative number")
        exact = Fraction(str(args.seconds)) * rate
        if args.rounding == "floor":
            frame = exact.numerator // exact.denominator
        elif args.rounding == "ceil":
            frame = -(-exact.numerator // exact.denominator)
        else:
            frame = math.floor(float(exact) + 0.5)
        quantized = Fraction(frame, 1) / rate
        payload = {"timestamp_seconds": args.seconds, "exact_frame_position": float(exact), "frame_index": frame,
                   "rounded_frame_timestamp_seconds": float(quantized), "quantization_error_seconds": float(quantized - Fraction(str(args.seconds))),
                   "rounding": args.rounding, "fps": f"{rate.numerator}/{rate.denominator}", "timebase_rule": "frame / fps"}
    emit_json(payload, args.out)
    return 0


def _cmd_easing(args: argparse.Namespace) -> int:
    if args.command == "list":
        emit_json({name: value for name, value in EASINGS.items()}, args.out)
        return 0
    rows = easing_samples(args.name, args.samples)
    if args.format == "svg":
        rendered = _svg_plot(args.name, rows)
        Path(args.out).write_text(rendered, encoding="utf-8") if args.out else sys.stdout.write(rendered)
    elif args.format == "csv":
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=["progress", "value", "velocity", "acceleration"])
        writer.writeheader()
        writer.writerows(rows)
        Path(args.out).write_text(stream.getvalue(), encoding="utf-8") if args.out else sys.stdout.write(stream.getvalue())
    else:
        emit_json({"easing": args.name, "kind": EASINGS[args.name]["kind"], "samples": rows,
                   "limits": ["velocity and acceleration are finite-difference estimates of normalized progress, not physical units"]}, args.out)
    return 0


def _validate_timeline(document: dict[str, Any]) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    def add(path: str, message: str, severity: str = "error") -> None:
        issues.append({"path": path, "message": message, "severity": severity})
    if document.get("schema") != "motion-graphics.timeline.v1":
        add("schema", "expected motion-graphics.timeline.v1")
    fps = document.get("fps")
    if isinstance(fps, dict):
        rate = Fraction(0, 1)
        try:
            rate = Fraction(int(fps["num"]), int(fps.get("den", 1)))
            if rate <= 0 or rate > 240:
                add("fps", "frame rate must be greater than 0 and at most 240 fps")
        except (KeyError, ValueError, ZeroDivisionError, TypeError):
            add("fps", "fps must contain positive integer num and den values")
    elif isinstance(fps, (int, float)) and math.isfinite(fps) and 0 < fps <= 240:
        rate = Fraction(str(fps))
    else:
        rate = Fraction(0, 1)
        add("fps", "frame rate must be a number or {num, den}")
    duration_frames = document.get("duration_frames")
    if not isinstance(duration_frames, int) or duration_frames < 1:
        add("duration_frames", "duration_frames must be a positive integer")
        duration_frames = 0
    track_ids: set[str] = set()
    tracks = document.get("tracks", [])
    if not isinstance(tracks, list):
        add("tracks", "tracks must be an array")
        tracks = []
    for ti, track in enumerate(tracks):
        base = f"tracks[{ti}]"
        if not isinstance(track, dict):
            add(base, "track must be an object")
            continue
        track_id = track.get("id")
        if not isinstance(track_id, str) or not track_id:
            add(f"{base}.id", "track id must be a non-empty string")
        elif track_id in track_ids:
            add(f"{base}.id", f"duplicate track id {track_id!r}")
        else:
            track_ids.add(track_id)
        keys = track.get("keyframes", [])
        if not isinstance(keys, list):
            add(f"{base}.keyframes", "keyframes must be an array")
            continue
        last = -1
        for ki, key in enumerate(keys):
            path = f"{base}.keyframes[{ki}]"
            frame = key.get("frame") if isinstance(key, dict) else None
            if not isinstance(frame, int) or frame < 0 or frame >= duration_frames:
                add(f"{path}.frame", f"frame must be an integer in [0, {max(0, duration_frames - 1)}]")
            elif frame <= last:
                add(f"{path}.frame", "keyframes must be strictly increasing and unique")
            else:
                last = frame
            ease = key.get("ease", "linear") if isinstance(key, dict) else "linear"
            if not isinstance(ease, str) or ease not in EASINGS:
                add(f"{path}.ease", f"unknown easing {ease!r}")
            if isinstance(key, dict) and "value" not in key:
                add(f"{path}.value", "keyframe requires a value")
        if len(keys) == 1:
            add(f"{base}.keyframes", "a one-key track has no interpolation interval", "warning")
    event_ids: set[str] = set()
    events = document.get("events", [])
    if not isinstance(events, list):
        add("events", "events must be an array")
        events = []
    for ei, event in enumerate(events):
        path = f"events[{ei}]"
        if not isinstance(event, dict):
            add(path, "event must be an object")
            continue
        eid = event.get("id")
        if not isinstance(eid, str) or not eid:
            add(f"{path}.id", "event id must be a non-empty string")
        elif eid in event_ids:
            add(f"{path}.id", f"duplicate event id {eid!r}")
        event_ids.add(eid)
        frame = event.get("frame")
        if not isinstance(frame, int) or frame < 0 or frame >= duration_frames:
            add(f"{path}.frame", "event frame is outside the timeline")
    if rate:
        seconds = float(Fraction(duration_frames, 1) / rate)
        if document.get("duration_seconds") is not None and abs(float(document["duration_seconds"]) - seconds) > 0.5 / float(rate):
            add("duration_seconds", f"declared duration differs from frame-derived duration ({seconds:.6f}s)", "warning")
    return issues


def _cmd_timeline(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.file).read_text(encoding="utf-8"))
    issues = _validate_timeline(data)
    fps = data.get("fps", {})
    try:
        if isinstance(fps, dict):
            rate = Fraction(int(fps.get("num", 0)), int(fps.get("den", 1)))
        else:
            rate = Fraction(str(fps))
    except (ValueError, ZeroDivisionError, TypeError):
        rate = Fraction(0, 1)
    frames = data.get("duration_frames", 0)
    payload = {"valid": not any(i["severity"] == "error" for i in issues), "issues": issues,
               "frame_rate": f"{rate.numerator}/{rate.denominator}", "duration_seconds": float(Fraction(frames, 1) / rate) if rate else None,
               "timing_model": "frame-indexed; seconds are derived as frame * denominator / numerator"}
    emit_json(payload, args.out)
    return 1 if not payload["valid"] else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Frame-accurate timing tools for motion graphics")
    sub = parser.add_subparsers(dest="group", required=True)
    easing = sub.add_parser("easing", help="sample and visualize easing curves")
    easingsub = easing.add_subparsers(dest="command", required=True)
    elist = easingsub.add_parser("list")
    elist.add_argument("--out")
    sample = easingsub.add_parser("sample")
    sample.add_argument("name", choices=sorted(EASINGS))
    sample.add_argument("--samples", type=int, default=101)
    sample.add_argument("--format", choices=["json", "csv", "svg"], default="json")
    sample.add_argument("--out")
    easing.set_defaults(handler=_cmd_easing)
    timeline = sub.add_parser("timeline", help="validate a frame-addressed timeline")
    timelinesub = timeline.add_subparsers(dest="command", required=True)
    validate = timelinesub.add_parser("validate")
    validate.add_argument("file")
    validate.add_argument("--out")
    timeline.set_defaults(handler=_cmd_timeline)
    convert = sub.add_parser("convert", help="convert timestamp and frame indices with rational FPS")
    convert.add_argument("--fps", required=True, help="rational or decimal frame rate, e.g. 24000/1001")
    source = convert.add_mutually_exclusive_group(required=True)
    source.add_argument("--frame", type=int)
    source.add_argument("--seconds", type=float)
    convert.add_argument("--rounding", choices=["floor", "ceil", "nearest"], default="nearest")
    convert.add_argument("--out")
    convert.set_defaults(handler=_cmd_convert)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.handler(args)


if __name__ == "__main__":
    from common import finish_cli
    raise SystemExit(finish_cli(main))
