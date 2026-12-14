#!/usr/bin/env python3
"""Local, dependency-light motion design inspection and authoring helpers."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
MAX_JSON_BYTES = 10 * 1024 * 1024
BUILTIN_EASINGS: dict[str, tuple[float, float, float, float]] = {
    "linear": (0.0, 0.0, 1.0, 1.0),
    "ease-in": (0.42, 0.0, 1.0, 1.0),
    "ease-out": (0.0, 0.0, 0.58, 1.0),
    "ease-in-out": (0.42, 0.0, 0.58, 1.0),
}


def result(tool: str, kind: str, *, status: str = "ok", inputs: dict[str, Any] | None = None,
           metrics: dict[str, Any] | None = None, findings: list[dict[str, Any]] | None = None,
           limitations: list[str] | None = None) -> dict[str, Any]:
    return {"schema_version": VERSION, "tool": tool, "status": status, "analysis_kind": kind,
            "inputs": inputs or {}, "metrics": metrics or {}, "findings": findings or [],
            "limitations": limitations or []}


def finding(code: str, severity: str, message: str, location: Any = None) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "severity": severity, "message": message}
    if location is not None:
        item["location"] = location
    return item


def read_json(path: str | Path) -> Any:
    file = Path(path)
    if file.stat().st_size > MAX_JSON_BYTES:
        raise ValueError(f"JSON exceeds the {MAX_JSON_BYTES}-byte input limit")
    try:
        return json.loads(file.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid JSON in {file}: {exc}") from exc


def _finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _valid_value(value: Any) -> bool:
    if _finite_number(value) or isinstance(value, str):
        return True
    if isinstance(value, list):
        return 1 <= len(value) <= 16 and all(_finite_number(x) for x in value)
    if isinstance(value, dict):
        return bool(value) and all(isinstance(k, str) and isinstance(v, (str, bool)) or _finite_number(v)
                                   for k, v in value.items())
    return False


def _safe_color(value: Any, fallback: str) -> str:
    if not isinstance(value, str):
        return fallback
    candidate = value.strip()
    if re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", candidate):
        return candidate
    if re.fullmatch(r"(?:rgb|rgba|hsl|hsla)\([0-9.,%\s/+-]+\)", candidate, re.I):
        return candidate
    if re.fullmatch(r"[a-zA-Z]{1,24}", candidate):
        return candidate
    return fallback


def _unique(values: list[str]) -> bool:
    return len(values) == len(set(values))


def _valid_easing(easing: Any) -> tuple[bool, str]:
    if easing is None or easing in ("linear", "hold", "ease-in", "ease-out", "ease-in-out", "step-start", "step-end"):
        return True, ""
    if isinstance(easing, dict) and easing.get("type") == "cubic-bezier":
        controls = easing.get("control_points")
        if not isinstance(controls, list) or len(controls) != 4 or not all(_finite_number(x) for x in controls):
            return False, "cubic-bezier requires four finite control points"
        if not 0 <= controls[0] <= 1 or not 0 <= controls[2] <= 1:
            return False, "cubic-bezier x control points must be in [0, 1] for time easing"
        return True, ""
    return False, "unsupported easing declaration"


def validate_scene(scene: Any) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    if not isinstance(scene, dict):
        return result("validate", "deterministic", status="error",
                      findings=[finding("SCENE_OBJECT", "error", "scene document must be a JSON object")])
    if scene.get("schema_version") != "1.0.0":
        findings.append(finding("SCHEMA_VERSION", "error", "schema_version must be 1.0.0", "schema_version"))
    meta = scene.get("scene")
    if not isinstance(meta, dict):
        findings.append(finding("SCENE_META", "error", "scene metadata object is required", "scene"))
        meta = {}
    if not isinstance(meta.get("id"), str) or not meta.get("id"):
        findings.append(finding("SCENE_ID", "error", "scene.id must be a non-empty string", "scene.id"))
    for key in ("width", "height"):
        if not isinstance(meta.get(key), int) or isinstance(meta.get(key), bool) or meta.get(key, 0) <= 0:
            findings.append(finding("SCENE_DIMENSION", "error", f"scene.{key} must be a positive integer", f"scene.{key}"))
    for key in ("frame_rate", "duration_ms"):
        if not _finite_number(meta.get(key)) or meta.get(key, 0) <= 0:
            findings.append(finding("SCENE_TIMING", "error", f"scene.{key} must be a positive finite number", f"scene.{key}"))
    if _finite_number(meta.get("frame_rate")) and meta["frame_rate"] > 1000:
        findings.append(finding("FRAME_RATE_RANGE", "error", "scene.frame_rate must not exceed 1000", "scene.frame_rate"))
    timeline = scene.get("timeline")
    if not isinstance(timeline, dict):
        findings.append(finding("TIMELINE_OBJECT", "error", "timeline object is required", "timeline"))
        timeline = {}
    duration = timeline.get("duration_ms")
    if not _finite_number(duration) or duration <= 0:
        findings.append(finding("TIMELINE_DURATION", "error", "timeline.duration_ms must be positive", "timeline.duration_ms"))
        duration = 0
    elif _finite_number(meta.get("duration_ms")) and abs(duration - meta["duration_ms"]) > 0.01:
        findings.append(finding("DURATION_MISMATCH", "warning", "scene and timeline durations differ", "timeline.duration_ms"))

    elements = scene.get("elements")
    if not isinstance(elements, list):
        findings.append(finding("ELEMENTS_ARRAY", "error", "elements must be an array", "elements"))
        elements = []
    element_ids = [x.get("id") for x in elements if isinstance(x, dict) and isinstance(x.get("id"), str)]
    if len(element_ids) != sum(isinstance(x, dict) for x in elements):
        findings.append(finding("ELEMENT_ID", "error", "every element must have a string id", "elements"))
    if not _unique(element_ids):
        findings.append(finding("DUPLICATE_ELEMENT", "error", "element ids must be unique", "elements"))
    element_set = set(element_ids)
    allowed_kinds = {"shape", "text", "image", "video", "group", "camera", "particle-system", "custom"}
    for i, element in enumerate(elements):
        if not isinstance(element, dict):
            findings.append(finding("ELEMENT_OBJECT", "error", "element must be an object", f"elements[{i}]"))
            continue
        if element.get("kind") not in allowed_kinds:
            findings.append(finding("ELEMENT_KIND", "error", "element kind is missing or unsupported", f"elements[{i}].kind"))
        if "properties" in element and not isinstance(element["properties"], dict):
            findings.append(finding("ELEMENT_PROPERTIES", "error", "element.properties must be an object", f"elements[{i}].properties"))
        if "transform" in element and not isinstance(element["transform"], dict):
            findings.append(finding("ELEMENT_TRANSFORM", "error", "element.transform must be an object", f"elements[{i}].transform"))

    tracks = timeline.get("tracks")
    if not isinstance(tracks, list):
        findings.append(finding("TRACKS_ARRAY", "error", "timeline.tracks must be an array", "timeline.tracks"))
        tracks = []
    track_ids = [x.get("id") for x in tracks if isinstance(x, dict) and isinstance(x.get("id"), str)]
    if len(track_ids) != sum(isinstance(x, dict) for x in tracks):
        findings.append(finding("TRACK_ID", "error", "every track must have a string id", "timeline.tracks"))
    if not _unique(track_ids):
        findings.append(finding("DUPLICATE_TRACK", "error", "track ids must be unique", "timeline.tracks"))

    keyframe_count = 0
    frame_gaps: list[float] = []
    for index, track in enumerate(tracks):
        if not isinstance(track, dict):
            findings.append(finding("TRACK_OBJECT", "error", "track must be an object", f"timeline.tracks[{index}]"))
            continue
        loc = f"timeline.tracks[{index}]"
        if track.get("target") not in element_set:
            findings.append(finding("UNKNOWN_TARGET", "error", "track target does not match an element id", loc + ".target"))
        if not isinstance(track.get("property"), str) or not track["property"]:
            findings.append(finding("TRACK_PROPERTY", "error", "track property must be a non-empty string", loc + ".property"))
        frames = track.get("keyframes")
        if not isinstance(frames, list) or not frames:
            findings.append(finding("KEYFRAMES_ARRAY", "error", "track must contain at least one keyframe", loc + ".keyframes"))
            continue
        times: list[float] = []
        for j, keyframe in enumerate(frames):
            keyframe_count += 1
            k_loc = f"{loc}.keyframes[{j}]"
            if not isinstance(keyframe, dict):
                findings.append(finding("KEYFRAME_OBJECT", "error", "keyframe must be an object", k_loc))
                continue
            t = keyframe.get("time_ms")
            if not _finite_number(t) or t < 0:
                findings.append(finding("KEYFRAME_TIME", "error", "time_ms must be a finite non-negative number", k_loc + ".time_ms"))
                continue
            times.append(float(t))
            if duration and t > duration:
                findings.append(finding("KEYFRAME_OUT_OF_RANGE", "error", "keyframe exceeds timeline duration", k_loc + ".time_ms"))
            if "value" not in keyframe:
                findings.append(finding("KEYFRAME_VALUE", "error", "keyframe value is required", k_loc + ".value"))
            elif not _valid_value(keyframe["value"]):
                findings.append(finding("KEYFRAME_VALUE_TYPE", "error", "value must be finite scalar, string, numeric vector, or simple scalar object", k_loc + ".value"))
            if keyframe.get("interpolation") not in (None, "linear", "hold"):
                findings.append(finding("INTERPOLATION_INVALID", "error", "unsupported interpolation method", k_loc + ".interpolation"))
            easing_ok, why = _valid_easing(keyframe.get("easing"))
            if not easing_ok:
                findings.append(finding("EASING_INVALID", "error", why, k_loc + ".easing"))
        if any(b <= a for a, b in zip(times, times[1:])):
            findings.append(finding("KEYFRAME_ORDER", "error", "keyframe times must be strictly increasing", loc + ".keyframes"))
        frame_gaps.extend(b - a for a, b in zip(times, times[1:]) if b > a)

        property_name = track.get("property")
        if isinstance(property_name, str) and property_name.lower() in {"left", "top", "width", "height", "margin", "padding", "inset"}:
            findings.append(finding("LAYOUT_PROPERTY", "warning", "layout-affecting animation may trigger reflow; profile this in context", loc + ".property"))
        loop = track.get("loop")
        if loop is not None and (not isinstance(loop, dict) or loop.get("mode") not in {"repeat", "ping-pong"}):
            findings.append(finding("LOOP_INVALID", "error", "loop must declare repeat or ping-pong mode", loc + ".loop"))
        if isinstance(loop, dict) and loop.get("count") is not None and (not isinstance(loop.get("count"), int) or isinstance(loop.get("count"), bool) or loop["count"] < 1):
            findings.append(finding("LOOP_COUNT_INVALID", "error", "loop count must be a positive integer or null", loc + ".loop.count"))
        if isinstance(loop, dict) and loop.get("count") is None and len(frames) > 1:
            if frames[0].get("value") != frames[-1].get("value"):
                findings.append(finding("LOOP_SEAM", "warning", "infinite loop endpoints differ; inspect the seam or define a compatible variant", loc + ".loop"))
    events = timeline.get("events", [])
    if not isinstance(events, list):
        findings.append(finding("EVENTS_ARRAY", "error", "timeline.events must be an array", "timeline.events"))
        events = []
    event_ids = []
    for i, event in enumerate(events):
        if not isinstance(event, dict) or not isinstance(event.get("id"), str) or not _finite_number(event.get("time_ms")):
            findings.append(finding("EVENT_INVALID", "error", "event requires string id and numeric time_ms", f"timeline.events[{i}]"))
            continue
        event_ids.append(event["id"])
        if not isinstance(event.get("type"), str) or not event["type"]:
            findings.append(finding("EVENT_TYPE", "error", "event.type must be a non-empty string", f"timeline.events[{i}].type"))
        if event["time_ms"] < 0 or event["time_ms"] > duration:
            findings.append(finding("EVENT_OUT_OF_RANGE", "error", "event is outside timeline duration", f"timeline.events[{i}].time_ms"))
    if not _unique(event_ids):
        findings.append(finding("DUPLICATE_EVENT", "error", "event ids must be unique", "timeline.events"))

    markers = scene.get("markers", [])
    if not isinstance(markers, list):
        findings.append(finding("MARKERS_ARRAY", "error", "markers must be an array", "markers"))
        markers = []
    marker_ids: list[str] = []
    for i, marker in enumerate(markers):
        if not isinstance(marker, dict) or not isinstance(marker.get("id"), str) or not _finite_number(marker.get("time_ms")):
            findings.append(finding("MARKER_INVALID", "error", "marker requires string id and numeric time_ms", f"markers[{i}]"))
            continue
        marker_ids.append(marker["id"])
        if marker["time_ms"] < 0 or marker["time_ms"] > duration:
            findings.append(finding("MARKER_OUT_OF_RANGE", "error", "marker is outside timeline duration", f"markers[{i}].time_ms"))
    if not _unique(marker_ids):
        findings.append(finding("DUPLICATE_MARKER", "error", "marker ids must be unique", "markers"))

    dependencies = timeline.get("dependencies", [])
    if not isinstance(dependencies, list):
        findings.append(finding("DEPENDENCIES_ARRAY", "error", "dependencies must be an array", "timeline.dependencies"))
        dependencies = []
    known_nodes = set(track_ids) | set(event_ids)
    graph: dict[str, list[str]] = {}
    for i, edge in enumerate(dependencies):
        if not isinstance(edge, dict) or edge.get("after") not in known_nodes or edge.get("target") not in known_nodes:
            findings.append(finding("DEPENDENCY_REFERENCE", "error", "dependency endpoints must reference track or event ids", f"timeline.dependencies[{i}]"))
            continue
        graph.setdefault(edge["after"], []).append(edge["target"])
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(node: str) -> bool:
        if node in visiting:
            return False
        if node in visited:
            return True
        visiting.add(node)
        if not all(visit(child) for child in graph.get(node, [])):
            return False
        visiting.remove(node)
        visited.add(node)
        return True
    if any(not visit(node) for node in list(graph)):
        findings.append(finding("DEPENDENCY_CYCLE", "error", "temporal dependencies must be acyclic", "timeline.dependencies"))

    status = "error" if any(x["severity"] == "error" for x in findings) else "warning" if findings else "ok"
    return result("validate", "deterministic", status=status,
                  metrics={"elements": len(elements), "tracks": len(tracks), "keyframes": keyframe_count,
                           "events": len(event_ids), "markers": len(marker_ids),
                           "keyframe_gap_ms_min": min(frame_gaps) if frame_gaps else None,
                           "keyframe_gap_ms_max": max(frame_gaps) if frame_gaps else None},
                  findings=findings, limitations=["Validates core structural/temporal constraints; JSON Schema can enforce additional shape and type rules."])


def _ease_value(t: float, controls: tuple[float, float, float, float]) -> float:
    x1, y1, x2, y2 = controls
    def cubic(a: float, b: float, u: float) -> float:
        return 3 * (1 - u) ** 2 * u * a + 3 * (1 - u) * u * u * b + u ** 3
    lo, hi = 0.0, 1.0
    for _ in range(48):
        u = (lo + hi) / 2
        if cubic(x1, x2, u) < t:
            lo = u
        else:
            hi = u
    return cubic(y1, y2, (lo + hi) / 2)


def easing_report(name: str, samples: int, controls: tuple[float, float, float, float] | None = None) -> dict[str, Any]:
    if samples < 2 or samples > 10001:
        raise ValueError("samples must be between 2 and 10001")
    if name == "cubic-bezier":
        if controls is None:
            raise ValueError("cubic-bezier requires control points")
        curve = controls
    else:
        curve = BUILTIN_EASINGS[name]
    points = [{"t": i / (samples - 1), "value": _ease_value(i / (samples - 1), curve)} for i in range(samples)]
    y = [p["value"] for p in points]
    return result("easing", "deterministic", inputs={"curve": name, "control_points": list(curve), "samples": samples},
                  metrics={"points": points, "output_min": min(y), "output_max": max(y),
                           "monotonic": all(b >= a for a, b in zip(y, y[1:])),
                           "overshoots_unit_interval": min(y) < 0 or max(y) > 1},
                  limitations=["Samples the mathematical timing curve; it does not measure perceived smoothness on a display."])


def spring_report(stiffness: float, damping: float, mass: float, duration: float, fps: float,
                  start: float, target: float, velocity: float) -> dict[str, Any]:
    if min(stiffness, mass, duration, fps) <= 0 or damping < 0 or fps > 1000 or duration > 600:
        raise ValueError("stiffness, mass, duration must be positive; damping non-negative; fps <= 1000 and duration <= 600s")
    if not all(math.isfinite(x) for x in (stiffness, damping, mass, duration, fps, start, target, velocity)):
        raise ValueError("spring values must be finite")
    dt = 1.0 / fps
    steps = math.ceil(duration * fps)
    if steps > 250_000:
        raise ValueError("spring sample cap exceeded (250000 steps)")
    x, v = start, velocity
    samples: list[dict[str, float]] = []
    max_overshoot = 0.0
    settle_at = None
    stable_count = 0
    threshold = max(abs(target - start) * 0.02, 0.001)
    for i in range(steps + 1):
        t = min(duration, i / fps)
        samples.append({"time_s": round(t, 8), "position": x, "velocity": v})
        max_overshoot = max(max_overshoot, abs(x - target) if (target - start) * (x - target) > 0 else 0.0)
        if abs(x - target) <= threshold and abs(v) <= threshold:
            stable_count += 1
            if settle_at is None and stable_count >= max(2, int(fps * 0.08)):
                settle_at = max(0.0, t - (stable_count - 1) / fps)
        else:
            stable_count = 0
            settle_at = None
        if i < steps:
            acceleration = (-stiffness * (x - target) - damping * v) / mass
            v += acceleration * dt
            x += v * dt
            if not math.isfinite(x) or not math.isfinite(v) or abs(x) > 1e9 or abs(v) > 1e9:
                raise ValueError("spring diverged; use a smaller step or less aggressive parameters")
    return result("spring", "simulation", inputs={"stiffness": stiffness, "damping": damping, "mass": mass,
                  "duration_s": duration, "fps": fps, "start": start, "target": target, "initial_velocity": velocity,
                  "integrator": "semi-implicit-euler"},
                  metrics={"samples": samples, "sample_count": len(samples), "sampled_max_overshoot": max_overshoot,
                           "settling_time_s_heuristic": settle_at},
                  findings=[finding("SETTLING_HEURISTIC", "info", "settling time uses a 2% position/speed tolerance sustained for 80ms")],
                  limitations=["Idealized mass-spring-damper simulation with semi-implicit Euler; display, engine and perceptual results may differ."])


def token_report(family: str, base_ms: float, fmt: str) -> dict[str, Any]:
    presets = {"interface": (1, 1.5, 2.2, 3.2), "editorial": (1, 2, 3.5, 6.0), "game": (0.6, 1, 1.8, 3.0)}
    if family not in presets or base_ms <= 0 or base_ms > 10000:
        raise ValueError("family must be interface/editorial/game and base duration in (0, 10000]")
    names = ("response", "transition", "emphasis", "chapter")
    ms = [round(base_ms * multiplier) for multiplier in presets[family]]
    tokens = {"schema_version": VERSION, "family": family, "status": "starting-point",
              "durations_ms": dict(zip(names, ms)),
              "easings": {"enter": "ease-out", "exit": "ease-in", "move": "cubic-bezier(0.2,0.7,0.2,1)"},
              "intensity": {"reduced_motion": "replace spatial/decorative motion; preserve state feedback"}}
    if fmt == "css":
        css = [":root {"]
        css.extend(f"  --motion-{name}: {value}ms;" for name, value in tokens["durations_ms"].items())
        css.extend(["  --motion-ease-enter: cubic-bezier(0, 0, 0.58, 1);",
                    "  --motion-ease-exit: cubic-bezier(0.42, 0, 1, 1);",
                    "  --motion-ease-move: cubic-bezier(0.2, 0.7, 0.2, 1);", "}"])
        tokens["css"] = "\n".join(css)
    return result("tokens", "deterministic", inputs={"family": family, "base_ms": base_ms, "format": fmt},
                  metrics={"tokens": tokens},
                  findings=[finding("TOKEN_STARTING_POINT", "info", "tokens are editable starting values, not universal timing rules")],
                  limitations=["Values are generated deterministically from a small preset; tune them with context and visual review."])


def _lerp(a: Any, b: Any, t: float) -> Any:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a + (b - a) * t
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b) and all(_finite_number(x) for x in a + b):
        return [x + (y - x) * t for x, y in zip(a, b)]
    return a if t < 1 else b


def sample_track(track: dict[str, Any], at_ms: float) -> Any:
    frames = track.get("keyframes", [])
    if not frames:
        return None
    if at_ms <= frames[0]["time_ms"]:
        return frames[0].get("value")
    if at_ms >= frames[-1]["time_ms"]:
        return frames[-1].get("value")
    for left, right in zip(frames, frames[1:]):
        if left["time_ms"] <= at_ms <= right["time_ms"]:
            if left.get("interpolation") == "hold" or left.get("easing") == "hold":
                return left.get("value")
            t = (at_ms - left["time_ms"]) / (right["time_ms"] - left["time_ms"])
            easing = left.get("easing", "linear")
            if easing == "step-start":
                t = 1.0
            elif easing == "step-end":
                t = 0.0 if t < 1 else 1.0
            elif isinstance(easing, dict):
                t = _ease_value(t, tuple(easing["control_points"]))
            elif easing in BUILTIN_EASINGS:
                t = _ease_value(t, BUILTIN_EASINGS[easing])
            return _lerp(left.get("value"), right.get("value"), t)
    return frames[-1].get("value")


def storyboard_svg(scene: dict[str, Any], panels: int) -> str:
    meta = scene["scene"]
    width, height = meta["width"], meta["height"]
    duration = scene["timeline"]["duration_ms"]
    elements = scene.get("elements", [])
    tracks = scene.get("timeline", {}).get("tracks", [])
    columns = min(4, panels)
    scale = min(1.0, 320 / width, 210 / height)
    pw, ph = max(240, int(width * scale)), max(180, int(height * scale))
    gap, label_h = 18, 34
    rows = math.ceil(panels / columns)
    out_w, out_h = columns * pw + (columns + 1) * gap, rows * (ph + label_h) + (rows + 1) * gap
    background = html.escape(_safe_color(meta.get("background", "#f4f1ea"), "#f4f1ea"), quote=True)
    pieces = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {out_w} {out_h}">',
              '<style>text{font-family:system-ui,sans-serif}.caption{font-size:12px;fill:#25303a}.card{stroke:#c7ccd1;stroke-width:1}</style>',
              f'<rect width="100%" height="100%" fill="#e8ebef"/>']
    for panel in range(panels):
        t = duration * panel / max(1, panels - 1)
        row, col = divmod(panel, columns)
        ox, oy = gap + col * pw, gap + row * (ph + label_h)
        pieces.extend([f'<g transform="translate({ox} {oy})">', f'<rect class="card" width="{pw}" height="{ph}" fill="{background}"/>'])
        for element in elements:
            base = element.get("transform", {})
            tx, ty = (base.get("translate", [width / 2, height / 2]) + [0, 0])[:2]
            sc = (base.get("scale", [1, 1]) + [1, 1])[:2]
            rot = (base.get("rotate_deg", [0]) or [0])[0]
            opacity = 1.0
            for track in tracks:
                if track.get("target") != element.get("id"):
                    continue
                val = sample_track(track, t)
                prop = track.get("property")
                if prop == "translate" and isinstance(val, list):
                    tx, ty = (val + [0, 0])[:2]
                elif prop == "x" and _finite_number(val): tx = val
                elif prop == "y" and _finite_number(val): ty = val
                elif prop in ("scale", "transform.scale"):
                    if isinstance(val, list): sc = (val + [1, 1])[:2]
                    elif _finite_number(val): sc = [val, val]
                elif prop in ("rotate", "rotation", "rotate_deg") and _finite_number(val): rot = val
                elif prop == "opacity" and _finite_number(val): opacity = max(0, min(1, val))
            x, y = float(tx) * scale, float(ty) * scale
            sw, sh = max(1.0, 42 * scale * float(sc[0])), max(1.0, 42 * scale * float(sc[1]))
            props = element.get("properties", {})
            fill = html.escape(_safe_color(props.get("fill", "#4d8b85"), "#4d8b85"), quote=True)
            transform = f"translate({x:.2f} {y:.2f}) rotate({float(rot):.2f})"
            pieces.append(f'<g transform="{transform}" opacity="{opacity:.3f}">')
            if element.get("kind") == "text":
                txt = html.escape(str(props.get("text", element.get("id", "text"))))
                fs = min(56, max(8, float(props.get("font_size", 28)) * scale * float(sc[0])))
                pieces.append(f'<text text-anchor="middle" dominant-baseline="central" x="0" y="0" font-size="{fs:.1f}" fill="{fill}">{txt}</text>')
            elif props.get("shape") == "circle":
                pieces.append(f'<circle cx="0" cy="0" r="{max(sw, sh)/2:.2f}" fill="{fill}"/>')
            else:
                pieces.append(f'<rect x="{-sw/2:.2f}" y="{-sh/2:.2f}" width="{sw:.2f}" height="{sh:.2f}" rx="{min(12,sh/4):.2f}" fill="{fill}"/>')
            pieces.append('</g>')
        pieces.append(f'<text class="caption" x="8" y="{ph-8}">{t:.0f} ms</text></g>')
        label_y = oy + ph + 23
        pieces.append(f'<text class="caption" x="{ox}" y="{label_y}">Frame {panel+1} / {panels}</text>')
    pieces.append('</svg>')
    return "".join(pieces)


def _run(command: list[str], timeout: float = 60) -> subprocess.CompletedProcess[bytes]:
    try:
        return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"external command timed out after {timeout:g}s") from exc


def ffprobe_info(path: str) -> dict[str, Any]:
    executable = shutil.which("ffprobe")
    if not executable:
        raise ValueError("ffprobe was not found on PATH")
    file = Path(path).resolve()
    if not file.is_file():
        raise ValueError(f"media file not found: {file}")
    proc = _run([executable, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(file)])
    if proc.returncode:
        raise ValueError(proc.stderr.decode("utf-8", "replace")[:1000] or "ffprobe failed")
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    fmt = data.get("format", {})
    def fraction(value: str | None) -> float | None:
        if not value or value == "0/0": return None
        try:
            a, b = value.split("/", 1)
            return float(a) / float(b) if float(b) else None
        except (ValueError, ZeroDivisionError):
            return None
    return {"path": str(file), "file_size_bytes": file.stat().st_size,
            "duration_s": float(fmt["duration"]) if fmt.get("duration") else None,
            "format_name": fmt.get("format_name"), "video_codec": video.get("codec_name"),
            "width": video.get("width"), "height": video.get("height"),
            "frame_rate": fraction(video.get("avg_frame_rate")),
            "frame_count": int(video["nb_frames"]) if str(video.get("nb_frames", "")).isdigit() else None,
            "pixel_format": video.get("pix_fmt"), "color_space": video.get("color_space"),
            "audio_streams": sum(1 for s in streams if s.get("codec_type") == "audio")}


def video_audit(path: str, sample_fps: float) -> dict[str, Any]:
    info = ffprobe_info(path)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("ffmpeg was not found on PATH")
    if not 0 < sample_fps <= 30:
        raise ValueError("sample fps must be in (0, 30]")
    w, h = 160, 90
    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-i", path, "-vf",
               f"fps={sample_fps},scale={w}:{h}:flags=area", "-frames:v", "3000",
               "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
    proc = _run(command, timeout=180)
    if proc.returncode:
        raise ValueError(proc.stderr.decode("utf-8", "replace")[:1000] or "ffmpeg sampling failed")
    frame_size = w * h * 3
    raw = proc.stdout[:frame_size * 3000]
    count = len(raw) // frame_size
    duplicates, abrupt = 0, 0
    changes: list[float] = []
    previous = None
    for i in range(count):
        frame = raw[i * frame_size:(i + 1) * frame_size]
        if previous is not None:
            if frame == previous:
                duplicates += 1
                changes.append(0.0)
            else:
                changed = sum(1 for a, b in zip(frame, previous) if abs(a - b) > 24) / frame_size
                changes.append(changed)
                if changed >= 0.85:
                    abrupt += 1
        previous = frame
    findings = []
    if duplicates:
        findings.append(finding("SAMPLED_DUPLICATE_FRAMES", "warning", f"{duplicates} adjacent sampled frames are pixel-identical"))
    if abrupt:
        findings.append(finding("SAMPLED_ABRUPT_CHANGES", "warning", f"{abrupt} sampled changes affect at least 85% of RGB channels"))
    return result("video-audit", "measured", status="warning" if findings else "ok",
                  inputs={"path": path, "sample_fps": sample_fps, "sample_size": [w, h]},
                  metrics={**info, "sampled_frames": count, "adjacent_sampled_duplicates": duplicates,
                           "abrupt_sampled_changes": abrupt, "max_sampled_changed_channel_fraction": max(changes) if changes else None},
                  findings=findings,
                  limitations=["This is a low-resolution temporal sample (max 3000 frames); it can miss brief events and false-positive hard cuts, flashes or intentional impact frames.",
                               "Flash safety and WCAG conformance require separate contextual assessment."])


def svg_audit(path: str) -> dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    findings: list[dict[str, Any]] = []
    if re.search(r"<!\s*(DOCTYPE|ENTITY)", text, re.I):
        findings.append(finding("SVG_DTD_ENTITY", "error", "SVG must not declare DTD or entities"))
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        return result("svg-audit", "deterministic", status="error", findings=findings + [finding("SVG_XML", "error", str(exc))])
    nodes = list(root.iter())
    scripts, handlers, external, animate, css_urls, risky_data, foreign = [], [], [], [], [], [], []
    for node in nodes:
        tag = node.tag.rsplit("}", 1)[-1].lower()
        if tag == "script": scripts.append(node.tag)
        if tag == "foreignobject": foreign.append(tag)
        if tag in {"animate", "animatetransform", "animatemotion", "set"}: animate.append(tag)
        for key, value in node.attrib.items():
            name = key.rsplit("}", 1)[-1].lower()
            if name.startswith("on"): handlers.append(name)
            if name in {"href", "src"} and value:
                if value.lower().startswith("data:image/svg+xml"):
                    risky_data.append(value[:80])
                elif not value.startswith(("#", "data:image/png", "data:image/jpeg", "data:image/gif", "data:image/webp")):
                    external.append(value[:100])
            if name == "style":
                css_urls.extend(ref for ref in re.findall(r"url\(([^)]{0,160})\)", value, re.I)
                                if not ref.strip(" '\"\t").startswith("#"))
        if tag == "style" and node.text:
            css_urls.extend(ref for ref in re.findall(r"url\(([^)]{0,160})\)", node.text, re.I)
                            if not ref.strip(" '\"\t").startswith("#"))
            if re.search(r"@import|javascript\s*:", node.text, re.I):
                css_urls.append("@import or javascript: expression")
    if scripts: findings.append(finding("SVG_SCRIPT", "error", "script element present"))
    if handlers: findings.append(finding("SVG_EVENT_HANDLER", "error", "inline event handler present", sorted(set(handlers))))
    if external: findings.append(finding("SVG_EXTERNAL_REFERENCE", "warning", "external href/src reference found", external[:10]))
    if css_urls: findings.append(finding("SVG_CSS_REFERENCE", "warning", "CSS url/import reference found; inspect before preview", css_urls[:10]))
    if risky_data: findings.append(finding("SVG_NESTED_SVG_DATA", "warning", "embedded SVG data URL needs separate inspection", risky_data[:5]))
    if foreign: findings.append(finding("SVG_FOREIGN_OBJECT", "warning", "foreignObject content requires renderer-specific inspection"))
    if animate: findings.append(finding("SVG_ANIMATION", "info", "SVG includes SMIL animation elements", sorted(set(animate))))
    return result("svg-audit", "deterministic", status="error" if any(x["severity"] == "error" for x in findings) else "warning" if findings else "ok",
                  inputs={"path": path}, metrics={"nodes": len(nodes), "script_elements": len(scripts),
                  "event_handlers": len(handlers), "external_references": len(external), "css_references": len(css_urls),
                  "nested_svg_data_urls": len(risky_data), "foreign_object_elements": len(foreign), "smil_elements": len(animate)},
                  findings=findings,
                  limitations=["Static XML inspection does not sanitize SVG or prove safety of CSS, decoded data URLs, renderer behavior or referenced resources."])


def css_audit(path: str) -> dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    animated: set[str] = set()
    for match in re.finditer(r"@(?:keyframes|-webkit-keyframes)\s+[\w-]+\s*\{", text, re.S | re.I):
        depth, end = 1, match.end()
        while end < len(text) and depth:
            if text[end] == "{": depth += 1
            elif text[end] == "}": depth -= 1
            end += 1
        body = text[match.end():end - 1]
        animated.update(re.findall(r"([\w-]+)\s*:", body))
    transition_blocks = re.findall(r"transition(?:-property)?\s*:\s*([^;{}]+)", text, re.I)
    transitioned = set()
    for block in transition_blocks:
        cleaned = re.sub(r"\b\d*\.?\d+(?:ms|s)\b|cubic-bezier\([^)]*\)|steps\([^)]*\)", " ", block.lower())
        for token in re.findall(r"[a-z][a-z-]*", cleaned):
            if token not in {"ease", "ease-in", "ease-out", "ease-in-out", "linear", "step-start", "step-end", "all", "none"}:
                transitioned.add(token)
    animated |= transitioned
    findings: list[dict[str, Any]] = []
    layout = animated & {"left", "top", "right", "bottom", "width", "height", "margin", "padding", "inset"}
    if layout: findings.append(finding("CSS_LAYOUT_MOTION", "warning", "layout-affecting properties are animated; profile the target rendering pipeline", sorted(layout)))
    reduced = bool(re.search(r"@media[^{}]*prefers-reduced-motion\s*:\s*reduce", text, re.I))
    if not reduced: findings.append(finding("CSS_REDUCED_MOTION", "warning", "no prefers-reduced-motion rule was found"))
    infinite = bool(re.search(r"(?:animation|animation-iteration-count)\s*:[^;{}]*(?:infinite|infinite\s*;)|animation-iteration-count\s*:\s*infinite", text, re.I))
    if infinite: findings.append(finding("CSS_INFINITE_LOOP", "info", "infinite CSS animation declaration found; inspect purpose, pause and reduced variant"))
    return result("css-audit", "heuristic", status="warning" if any(f["severity"] == "warning" for f in findings) else "ok",
                  inputs={"path": path}, metrics={"animated_properties": sorted(animated), "layout_properties": sorted(layout),
                  "has_reduced_motion_rule": reduced, "has_infinite_loop": infinite}, findings=findings,
                  limitations=["Regex-based source scan, not a full CSS parser; selectors, variables, generated CSS and JavaScript animations may be missed."])


def accessibility_audit(scene: dict[str, Any]) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    tracks = scene.get("timeline", {}).get("tracks", [])
    variants = scene.get("motion_variants", {})
    reduced = variants.get("reduced") if isinstance(variants, dict) else None
    if not reduced:
        findings.append(finding("REDUCED_VARIANT_MISSING", "warning", "scene has no declared reduced-motion variant"))
    for track in tracks if isinstance(tracks, list) else []:
        if not isinstance(track, dict): continue
        loop = track.get("loop") if isinstance(track.get("loop"), dict) else {}
        if isinstance(track.get("loop"), dict) and loop.get("count") is None and track.get("role") == "decorative" and not reduced:
            findings.append(finding("DECORATIVE_LOOP_NO_REDUCED", "warning", "infinite decorative track has no reduced variant", track.get("id")))
        if track.get("property") in {"translate", "x", "y", "scale", "rotate", "rotation"} and not reduced:
            findings.append(finding("SPATIAL_MOTION_NO_REDUCED", "info", "spatial motion has no declared alternative", track.get("id")))
    return result("accessibility-audit", "heuristic", status="warning" if any(f["severity"] == "warning" for f in findings) else "ok",
                  metrics={"tracks_reviewed": len(tracks), "has_reduced_variant": bool(reduced)}, findings=findings,
                  limitations=["Checks scene metadata only; cannot evaluate flash thresholds, vestibular response, focus, keyboard access, pause controls, assistive technology or WCAG conformance."])


def family_report(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict) or not isinstance(data.get("members"), list) or not data["members"]:
        raise ValueError("family JSON must contain a non-empty members array")
    members = data["members"]
    durations: dict[str, list[float]] = {}
    easing: dict[str, set[str]] = {}
    findings = []
    for i, member in enumerate(members):
        if not isinstance(member, dict) or not isinstance(member.get("id"), str):
            raise ValueError(f"members[{i}] requires a string id")
        purpose = str(member.get("purpose", "unspecified"))
        if _finite_number(member.get("duration_ms")):
            durations.setdefault(purpose, []).append(float(member["duration_ms"]))
        if isinstance(member.get("easing"), str):
            easing.setdefault(purpose, set()).add(member["easing"])
    variance = {}
    for purpose, values in durations.items():
        mean = sum(values) / len(values)
        variance[purpose] = {"count": len(values), "mean_ms": mean, "min_ms": min(values), "max_ms": max(values),
                             "range_over_mean": (max(values) - min(values)) / mean if mean else None}
        if len(values) > 1 and mean > 0 and (max(values) - min(values)) / mean > 1.5:
            findings.append(finding("FAMILY_DURATION_SPREAD", "info", "wide declared duration range within one purpose; review whether the variance is intentional", purpose))
    return result("family", "heuristic", inputs={"family": data.get("family")},
                  metrics={"members": len(members), "duration_by_purpose": variance,
                           "easings_by_purpose": {k: sorted(v) for k, v in easing.items()}}, findings=findings,
                  limitations=["Reports declared duration/easing variation only; it does not judge visual consistency or direction of art."])


def keyframe_report(scene: dict[str, Any]) -> dict[str, Any]:
    rows = []
    findings = []
    for track in scene.get("timeline", {}).get("tracks", []):
        if not isinstance(track, dict):
            continue
        frames = track.get("keyframes", [])
        gaps, speeds = [], []
        for left, right in zip(frames, frames[1:]):
            dt = right.get("time_ms", 0) - left.get("time_ms", 0)
            if dt > 0:
                gaps.append(dt)
                a, b = left.get("value"), right.get("value")
                if _finite_number(a) and _finite_number(b):
                    speeds.append((b - a) / dt)
                elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b) and all(_finite_number(v) for v in a + b):
                    speeds.append(math.sqrt(sum((y - x) ** 2 for x, y in zip(a, b))) / dt)
        rows.append({"track_id": track.get("id"), "target": track.get("target"), "property": track.get("property"),
                     "keyframe_count": len(frames), "times_ms": [x.get("time_ms") for x in frames if isinstance(x, dict)],
                     "gaps_ms": gaps, "gap_min_ms": min(gaps) if gaps else None, "gap_max_ms": max(gaps) if gaps else None,
                     "average_segment_speed_per_ms": speeds})
        if len(frames) == 1:
            findings.append(finding("SINGLE_KEYFRAME", "info", "single keyframe is a static property assignment", track.get("id")))
    return result("keyframes", "deterministic", metrics={"track_count": len(rows), "tracks": rows}, findings=findings,
                  limitations=["Speed is an average between stored values; easing changes instantaneous speed between keyframes."])


def loop_report(scene: dict[str, Any]) -> dict[str, Any]:
    rows, findings = [], []
    for track in scene.get("timeline", {}).get("tracks", []):
        if not isinstance(track, dict) or not isinstance(track.get("loop"), dict):
            continue
        frames = track.get("keyframes", [])
        if not frames:
            continue
        first, last = frames[0].get("value"), frames[-1].get("value")
        equal, endpoint_distance = first == last, None
        if _finite_number(first) and _finite_number(last):
            endpoint_distance = abs(last - first)
        elif isinstance(first, list) and isinstance(last, list) and len(first) == len(last) and all(_finite_number(v) for v in first + last):
            endpoint_distance = math.sqrt(sum((a - b) ** 2 for a, b in zip(first, last)))
        rows.append({"track_id": track.get("id"), "mode": track["loop"].get("mode"), "count": track["loop"].get("count"),
                     "value_endpoints_equal": equal, "endpoint_distance": endpoint_distance})
        if track["loop"].get("count") is None and not equal:
            findings.append(finding("LOOP_VALUE_SEAM", "warning", "infinite loop does not return to its starting value", track.get("id")))
        if track["loop"].get("count") is None and len(frames) > 2:
            findings.append(finding("LOOP_VELOCITY_UNCHECKED", "info", "matching values do not establish velocity or acceleration continuity", track.get("id")))
    return result("loop-check", "deterministic", status="warning" if any(x["severity"] == "warning" for x in findings) else "ok",
                  metrics={"loop_tracks": len(rows), "tracks": rows}, findings=findings,
                  limitations=["Checks endpoint values only; it cannot prove perceptual seamlessness, derivative continuity or render loop quality."])


def estimate_size(duration_s: float, bitrate: int, width: int | None, height: int | None, fps: float | None) -> dict[str, Any]:
    if duration_s <= 0 or bitrate <= 0 or (width is not None and width <= 0) or (height is not None and height <= 0) or (fps is not None and fps <= 0):
        raise ValueError("duration, bitrate and supplied dimensions/fps must be positive")
    compressed = bitrate * duration_s / 8
    raw = None
    if width and height and fps:
        raw = width * height * 4 * fps * duration_s
    return result("estimate-size", "estimate", inputs={"duration_s": duration_s, "bitrate_bits_per_s": bitrate,
                  "width": width, "height": height, "fps": fps},
                  metrics={"estimated_compressed_bytes_at_constant_bitrate": round(compressed),
                           "estimated_uncompressed_rgba_bytes": round(raw) if raw is not None else None},
                  limitations=["Constant bitrate excludes container/metadata variance and variable-bitrate behavior; actual size depends on content, encoder, codec, settings and build."])


def main() -> int:
    parser = argparse.ArgumentParser(description="Motion design inspection and small authoring tools")
    parser.add_argument("--out", help="write JSON report to this file (storyboard uses a positional SVG output)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("validate", help="validate core scene and timeline rules")
    p.add_argument("scene")
    p = sub.add_parser("keyframes", help="analyze stored keyframe timing and segment spacing")
    p.add_argument("scene")
    p = sub.add_parser("loop-check", help="inspect declared loop endpoint values")
    p.add_argument("scene")
    p = sub.add_parser("easing", help="sample a deterministic easing curve")
    p.add_argument("curve", choices=[*BUILTIN_EASINGS, "cubic-bezier"])
    p.add_argument("--samples", type=int, default=21)
    p.add_argument("--controls", type=float, nargs=4, metavar=("X1", "Y1", "X2", "Y2"))
    p = sub.add_parser("spring", help="simulate a mass-spring-damper system")
    p.add_argument("--stiffness", type=float, default=170)
    p.add_argument("--damping", type=float, default=22)
    p.add_argument("--mass", type=float, default=1)
    p.add_argument("--duration", type=float, default=1.2)
    p.add_argument("--fps", type=float, default=60)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--target", type=float, default=1)
    p.add_argument("--velocity", type=float, default=0)
    p = sub.add_parser("tokens", help="generate a starter motion-token set")
    p.add_argument("--family", choices=["interface", "editorial", "game"], default="interface")
    p.add_argument("--base-ms", type=float, default=160)
    p.add_argument("--format", choices=["json", "css"], default="json")
    p = sub.add_parser("storyboard", help="render a simple SVG storyboard from the scene subset")
    p.add_argument("scene")
    p.add_argument("output")
    p.add_argument("--panels", type=int, default=5)
    p.add_argument("--force", action="store_true", help="replace an existing SVG output")
    p = sub.add_parser("video-info", help="measure file/container/stream metadata using ffprobe")
    p.add_argument("video")
    p = sub.add_parser("video-audit", help="sample video frames for duplicate and abrupt changes")
    p.add_argument("video")
    p.add_argument("--sample-fps", type=float, default=4)
    p = sub.add_parser("extract-frames", help="extract evenly spaced frames with FFmpeg")
    p.add_argument("video")
    p.add_argument("output_dir")
    p.add_argument("--interval", type=float, default=1.0)
    p.add_argument("--max-frames", type=int, default=300)
    p = sub.add_parser("contact-sheet", help="extract frames and compose a JPEG sheet with optional Pillow")
    p.add_argument("video")
    p.add_argument("output")
    p.add_argument("--interval", type=float, default=1.0)
    p.add_argument("--max-frames", type=int, default=100)
    p.add_argument("--columns", type=int, default=5)
    p.add_argument("--thumb-width", type=int, default=240)
    p = sub.add_parser("compare-frames", help="measure per-pixel differences using optional Pillow")
    p.add_argument("first")
    p.add_argument("second")
    p.add_argument("--threshold", type=int, default=16)
    p = sub.add_parser("svg-audit", help="inspect SVG structure and active/external references")
    p.add_argument("svg")
    p = sub.add_parser("css-audit", help="heuristically inspect motion declarations in CSS")
    p.add_argument("css")
    p = sub.add_parser("accessibility-audit", help="run metadata-only motion accessibility heuristics")
    p.add_argument("scene")
    p = sub.add_parser("family", help="compare declared timings for a motion family")
    p.add_argument("family_json")
    p = sub.add_parser("estimate-size", help="estimate size from bitrate and duration")
    p.add_argument("--duration", type=float, required=True)
    p.add_argument("--bitrate", type=int, default=8_000_000)
    p.add_argument("--width", type=int)
    p.add_argument("--height", type=int)
    p.add_argument("--fps", type=float)
    p = sub.add_parser("transcode", help="convert or optimize a local video with FFmpeg")
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--codec", choices=["libx264", "libx265", "libvpx-vp9", "prores_ks", "ffv1"], default="libx264")
    p.add_argument("--crf", type=int, default=20)
    p.add_argument("--bitrate", type=int, help="target video bitrate in bits per second; overrides CRF")
    p.add_argument("--preset", choices=["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"], default="medium")
    p.add_argument("--scale", help="optional output size WIDTH:HEIGHT, e.g. 1280:720")
    p.add_argument("--fps", type=float)
    p.add_argument("--audio", choices=["copy", "aac", "none"], default="copy")
    sub.add_parser("tools", help="list optional command-line tools available on PATH")
    args = parser.parse_args()
    try:
        if args.command == "validate":
            report = validate_scene(read_json(args.scene))
            report["inputs"] = {"path": args.scene}
        elif args.command == "keyframes":
            report = keyframe_report(read_json(args.scene)); report["inputs"] = {"path": args.scene}
        elif args.command == "loop-check":
            report = loop_report(read_json(args.scene)); report["inputs"] = {"path": args.scene}
        elif args.command == "easing":
            report = easing_report(args.curve, args.samples, tuple(args.controls) if args.controls else None)
        elif args.command == "spring":
            report = spring_report(args.stiffness, args.damping, args.mass, args.duration, args.fps, args.start, args.target, args.velocity)
        elif args.command == "tokens":
            report = token_report(args.family, args.base_ms, args.format)
        elif args.command == "storyboard":
            scene = read_json(args.scene)
            check = validate_scene(scene)
            if check["status"] == "error":
                report = check
            else:
                if args.panels < 2 or args.panels > 24: raise ValueError("panels must be between 2 and 24")
                output = Path(args.output)
                if output.exists() and not args.force: raise ValueError("storyboard output already exists; use --force to replace it")
                output.parent.mkdir(parents=True, exist_ok=True)
                svg = storyboard_svg(scene, args.panels)
                output.write_text(svg, encoding="utf-8")
                report = result("storyboard", "deterministic", inputs={"scene": args.scene, "output": str(output), "panels": args.panels},
                                metrics={"output_bytes": output.stat().st_size, "panels": args.panels,
                                         "supported_elements": ["shape", "text"], "supported_properties": ["translate", "x", "y", "scale", "rotate", "opacity"]},
                                limitations=["Simple procedural SVG preview, not a full renderer; masks, image sources, filters, camera, font shaping and arbitrary properties are not rendered."])
        elif args.command == "video-info":
            info = ffprobe_info(args.video)
            report = result("video-info", "measured", inputs={"path": args.video}, metrics=info,
                            limitations=["Metadata reflects this FFprobe build and source container; it does not verify decoded visual quality."])
        elif args.command == "video-audit":
            report = video_audit(args.video, args.sample_fps)
        elif args.command == "extract-frames":
            if args.interval <= 0 or args.max_frames < 1 or args.max_frames > 5000: raise ValueError("interval must be positive and max-frames in 1..5000")
            info = ffprobe_info(args.video)
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg: raise ValueError("ffmpeg was not found on PATH")
            outdir = Path(args.output_dir); outdir.mkdir(parents=True, exist_ok=True)
            if any(outdir.glob("frame-*.png")): raise ValueError("output directory already contains frame-*.png files; choose a fresh directory")
            pattern = str(outdir / "frame-%05d.png")
            proc = _run([ffmpeg, "-hide_banner", "-loglevel", "error", "-n", "-i", args.video, "-vf", f"fps=1/{args.interval}",
                         "-frames:v", str(args.max_frames), pattern], timeout=180)
            if proc.returncode: raise ValueError(proc.stderr.decode("utf-8", "replace")[:1000] or "ffmpeg frame extraction failed")
            files = sorted(str(x) for x in outdir.glob("frame-*.png"))
            report = result("extract-frames", "measured", inputs={"path": args.video, "interval_s": args.interval,
                            "max_frames": args.max_frames}, metrics={"extracted_frames": len(files), "files": files,
                            "source_duration_s": info["duration_s"]},
                            limitations=["FFmpeg filters and available codecs vary by build; sampled frames cannot reveal every transient visual artifact."])
        elif args.command == "contact-sheet":
            if args.columns < 1 or args.thumb_width < 32 or args.max_frames < 1 or args.interval <= 0: raise ValueError("columns >= 1, thumb-width >= 32, max-frames >= 1 and positive interval required")
            out = Path(args.output)
            if out.exists(): raise ValueError("output already exists; choose a new path to avoid overwriting")
            out.parent.mkdir(parents=True, exist_ok=True)
            try:
                from PIL import Image, ImageDraw
            except ImportError:
                Image = ImageDraw = None
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg: raise ValueError("ffmpeg was not found on PATH")
            if Image is not None:
                with tempfile.TemporaryDirectory(prefix="motionkit-") as temp:
                    extracted = Path(temp)
                    proc = _run([ffmpeg, "-hide_banner", "-loglevel", "error", "-i", args.video, "-vf", f"fps=1/{args.interval}",
                                 "-frames:v", str(args.max_frames), str(extracted / "frame-%05d.jpg")], timeout=180)
                    if proc.returncode: raise ValueError(proc.stderr.decode("utf-8", "replace")[:1000] or "ffmpeg frame extraction failed")
                    paths = sorted(extracted.glob("frame-*.jpg"))
                    if not paths: raise ValueError("no frames extracted")
                    thumbs = []
                    for path in paths:
                        im = Image.open(path).convert("RGB")
                        tw = args.thumb_width; th = max(1, round(im.height * tw / im.width))
                        thumbs.append((im.resize((tw, th)), path.name))
                    cell_h = thumbs[0][0].height + 28
                    rows = math.ceil(len(thumbs) / args.columns)
                    sheet = Image.new("RGB", (args.columns * args.thumb_width, rows * cell_h), "#edf0f3")
                    draw = ImageDraw.Draw(sheet)
                    for i, (im, name) in enumerate(thumbs):
                        x, y = (i % args.columns) * args.thumb_width, (i // args.columns) * cell_h
                        sheet.paste(im, (x, y)); draw.text((x + 4, y + im.height + 4), name, fill="#18212b")
                    sheet.save(out, quality=92)
                frame_count, method = len(paths), "ffmpeg + Pillow thumbnails"
            else:
                info = ffprobe_info(args.video)
                estimated_frames = min(args.max_frames, max(1, math.ceil((info["duration_s"] or args.interval) / args.interval)))
                rows = math.ceil(estimated_frames / args.columns)
                vf = f"fps=1/{args.interval},scale={args.thumb_width}:-2,tile={args.columns}x{rows}:padding=8:margin=8:color=0xedf0f3"
                proc = _run([ffmpeg, "-hide_banner", "-loglevel", "error", "-n", "-i", args.video, "-vf", vf,
                             "-frames:v", "1", str(out)], timeout=180)
                if proc.returncode:
                    if out.exists(): out.unlink()
                    raise ValueError(proc.stderr.decode("utf-8", "replace")[:1000] or "FFmpeg tile contact sheet failed")
                frame_count, method = estimated_frames, "FFmpeg tile filter; frame count estimated from duration/interval"
            report = result("contact-sheet", "measured", inputs={"video": args.video, "output": args.output},
                            metrics={"frames": frame_count, "columns": args.columns, "method": method,
                                     "output_bytes": Path(args.output).stat().st_size},
                            limitations=["JPEG thumbnails are lossy and intended for inspection; timing is represented only by sample order."] +
                            (["Without Pillow, frame count is estimated from duration and extraction interval; FFmpeg may leave unused cells."] if Image is None else []))
        elif args.command == "compare-frames":
            if not 0 <= args.threshold <= 255: raise ValueError("threshold must be in 0..255")
            try:
                from PIL import Image, ImageChops, ImageStat
            except ImportError:
                Image = ImageChops = ImageStat = None
            if Image is not None:
                a, b = Image.open(args.first).convert("RGB"), Image.open(args.second).convert("RGB")
                if a.size != b.size: raise ValueError("frames must have equal dimensions")
                diff = ImageChops.difference(a, b)
                stat = ImageStat.Stat(diff)
                pixels = list(diff.getdata())
                changed = sum(1 for rgb in pixels if max(rgb) > args.threshold)
                metrics = {"dimensions": list(a.size), "mean_absolute_error_per_channel": sum(stat.mean) / 3,
                           "changed_pixel_fraction": changed / len(pixels), "pixel_count": len(pixels), "method": "Pillow RGB pixel difference"}
                limitations = ["Pixel differences depend on alignment, color management, rasterization and compression; they do not measure perceptual quality."]
            else:
                ffmpeg = shutil.which("ffmpeg")
                if not ffmpeg: raise ValueError("compare-frames requires Pillow or FFmpeg")
                info_a, info_b = ffprobe_info(args.first), ffprobe_info(args.second)
                if [info_a["width"], info_a["height"]] != [info_b["width"], info_b["height"]]: raise ValueError("frames must have equal dimensions")
                proc = _run([ffmpeg, "-hide_banner", "-loglevel", "info", "-i", args.first, "-i", args.second,
                             "-lavfi", "psnr", "-f", "null", "-"], timeout=120)
                if proc.returncode: raise ValueError(proc.stderr.decode("utf-8", "replace")[-1200:] or "FFmpeg PSNR comparison failed")
                log = proc.stderr.decode("utf-8", "replace")
                matches = re.findall(r"(?:average:|psnr_avg:)(inf|[-+]?\d+(?:\.\d+)?)", log, re.I)
                if not matches: raise ValueError("FFmpeg completed but did not report PSNR for the input pair")
                psnr = None if matches[-1].lower() == "inf" else float(matches[-1])
                metrics = {"dimensions": [info_a["width"], info_a["height"]], "psnr_db": psnr,
                           "pixel_count": info_a["width"] * info_a["height"], "method": "FFmpeg PSNR filter"}
                limitations = ["PSNR is a signal metric, not perceptual quality; it depends on alignment, colorspace and input decoding."]
            report = result("compare-frames", "measured", inputs={"first": args.first, "second": args.second, "threshold": args.threshold},
                            metrics=metrics, limitations=limitations)
        elif args.command == "svg-audit":
            report = svg_audit(args.svg)
            report["inputs"] = {"path": args.svg}
        elif args.command == "css-audit":
            report = css_audit(args.css)
            report["inputs"] = {"path": args.css}
        elif args.command == "accessibility-audit":
            report = accessibility_audit(read_json(args.scene))
            report["inputs"] = {"path": args.scene}
        elif args.command == "family":
            report = family_report(read_json(args.family_json))
            report["inputs"]["path"] = args.family_json
        elif args.command == "estimate-size":
            report = estimate_size(args.duration, args.bitrate, args.width, args.height, args.fps)
        elif args.command == "transcode":
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg: raise ValueError("ffmpeg was not found on PATH")
            source, output = Path(args.input), Path(args.output)
            if not source.is_file(): raise ValueError(f"input file not found: {source}")
            if output.exists(): raise ValueError("output already exists; choose a new path to avoid overwriting")
            if not 0 <= args.crf <= 63: raise ValueError("crf must be in 0..63")
            if args.bitrate is not None and args.bitrate < 1: raise ValueError("bitrate must be positive")
            source_info = ffprobe_info(str(source))
            filters = []
            output_dimensions = [source_info["width"], source_info["height"]]
            if args.scale:
                if not re.fullmatch(r"\d{1,5}:\d{1,5}", args.scale): raise ValueError("scale must be WIDTH:HEIGHT using positive integers")
                sw, sh = (int(x) for x in args.scale.split(":"))
                if not sw or not sh: raise ValueError("scale dimensions must be positive")
                output_dimensions = [sw, sh]
                filters.append(f"scale={sw}:{sh}")
            if args.fps is not None:
                if not 0 < args.fps <= 240: raise ValueError("fps must be in (0, 240]")
                filters.append(f"fps={args.fps:g}")
            if args.codec in {"libx264", "libx265", "libvpx-vp9"}:
                if any(not isinstance(size, int) or size % 2 for size in output_dimensions):
                    raise ValueError("default yuv420p output requires even width and height; choose an even --scale size")
            command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-n", "-i", str(source)]
            if filters: command.extend(["-vf", ",".join(filters)])
            command.extend(["-c:v", args.codec])
            if args.bitrate is not None:
                command.extend(["-b:v", str(args.bitrate)])
                if args.codec == "libvpx-vp9": command.extend(["-crf", str(args.crf)])
            else:
                if args.codec in {"libx264", "libx265", "libvpx-vp9"}: command.extend(["-crf", str(args.crf)])
            if args.codec in {"libx264", "libx265"}: command.extend(["-preset", args.preset])
            if args.codec == "libvpx-vp9" and args.bitrate is None: command.extend(["-b:v", "0"])
            if args.codec in {"libx264", "libx265", "libvpx-vp9"}: command.extend(["-pix_fmt", "yuv420p"])
            if args.audio == "none": command.append("-an")
            else: command.extend(["-c:a", args.audio])
            if output.suffix.lower() in {".mp4", ".mov"}: command.extend(["-movflags", "+faststart"])
            output.parent.mkdir(parents=True, exist_ok=True)
            command.append(str(output))
            proc = _run(command, timeout=1800)
            if proc.returncode:
                if output.exists(): output.unlink()
                raise ValueError(proc.stderr.decode("utf-8", "replace")[:2000] or "ffmpeg transcode failed")
            dest_info = ffprobe_info(str(output))
            source_bytes, dest_bytes = source.stat().st_size, output.stat().st_size
            report = result("transcode", "measured", inputs={"input": str(source), "output": str(output), "codec": args.codec,
                            "crf": args.crf if args.bitrate is None else None, "bitrate": args.bitrate, "scale": args.scale,
                            "fps": args.fps, "audio": args.audio},
                            metrics={"source_bytes": source_bytes, "output_bytes": dest_bytes,
                                     "size_change_fraction": (dest_bytes - source_bytes) / source_bytes if source_bytes else None,
                                     "output": dest_info},
                            limitations=["Compression ratio is measured for this input and FFmpeg build; visual quality requires reviewing the encoded output at target scale and playback speed.",
                                         "Codec patent and distribution terms are independent of FFmpeg's software license."])
        elif args.command == "tools":
            available = {name: shutil.which(name) is not None for name in ["ffmpeg", "ffprobe", "chromium", "chromium-browser", "google-chrome", "blender", "godot", "manim"]}
            report = result("tools", "deterministic", metrics={"available_on_path": available,
                            "python": sys.version.split()[0], "pillow_importable": __import__("importlib.util").util.find_spec("PIL") is not None})
        else:
            raise ValueError("unhandled command")
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1 if report.get("status") == "error" else 0
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        error = result(args.command, "deterministic", status="error", findings=[finding("TOOL_ERROR", "error", str(exc))])
        print(json.dumps(error, ensure_ascii=False, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
