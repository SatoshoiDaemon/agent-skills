#!/usr/bin/env python3
"""Reproducible calculations and simulations for motion design trade-offs."""
from __future__ import annotations
import argparse
import json
import math
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import motionkit


def run() -> dict:
    seed = 17
    results = []
    curves = {}
    for name in ("linear", "ease-in", "ease-out", "ease-in-out"):
        report = motionkit.easing_report(name, 101)
        points = report["metrics"]["points"]
        curves[name] = {"t_25": points[25]["value"], "t_50": points[50]["value"], "t_75": points[75]["value"],
                        "overshoots": report["metrics"]["overshoots_unit_interval"]}
    results.append({"id": "interpolation-curves", "analysis_kind": "deterministic", "parameters": {"samples": 101},
                    "result": curves, "limitations": ["Curve samples do not measure perceived motion or display rendering."]})

    spring_by_fps = {}
    trajectories = {}
    for fps in (24, 30, 60, 120):
        report = motionkit.spring_report(170, 22, 1, 1.2, fps, 0, 1, 0)
        samples = report["metrics"]["samples"]
        spring_by_fps[str(fps)] = {"sample_count": len(samples), "sampled_max_overshoot": report["metrics"]["sampled_max_overshoot"],
                                   "settling_time_s_heuristic": report["metrics"]["settling_time_s_heuristic"]}
        trajectories[fps] = samples
    common = [i / 60 for i in range(73)]
    def nearest(samples: list[dict], t: float) -> float:
        return min(samples, key=lambda s: abs(s["time_s"] - t))["position"]
    max_delta = max(abs(nearest(trajectories[24], t) - nearest(trajectories[120], t)) for t in common)
    results.append({"id": "spring-frame-rates", "analysis_kind": "simulation", "parameters": {"stiffness": 170, "damping": 22,
                    "mass": 1, "duration_s": 1.2, "fps": [24, 30, 60, 120], "integrator": "semi-implicit-euler"},
                    "result": {"per_fps": spring_by_fps, "max_position_difference_24_vs_120_at_common_samples": max_delta},
                    "limitations": ["The integrator timestep changes with fps; this ideal model does not represent an engine or real display."]})

    durations, count, stagger = [700] * 4, 4, 160
    schedules = {}
    for mode in ("simultaneous", "sequential", "stagger"):
        starts = [0 if mode == "simultaneous" else i * (durations[i] if mode == "sequential" else stagger) for i in range(count)]
        ends = [s + d for s, d in zip(starts, durations)]
        schedules[mode] = {"start_ms": starts, "end_ms": ends, "total_duration_ms": max(ends), "overlap_ms": sum(durations) - max(ends)}
    results.append({"id": "timing-strategies", "analysis_kind": "deterministic", "parameters": {"items": count, "item_duration_ms": durations,
                    "stagger_ms": stagger}, "result": schedules,
                    "limitations": ["Schedule math only; it does not judge hierarchy, workload or storytelling."]})

    t_interrupt, duration, distance = .35, 1.0, 100.0
    current = distance * t_interrupt / duration
    reverse_start = distance
    results.append({"id": "interruption-policy", "analysis_kind": "simulation", "parameters": {"distance": distance, "duration_s": duration,
                    "retarget_at_s": t_interrupt, "new_target": 0}, "result": {
                    "current_value_at_interrupt": current,
                    "naive_restart_at_opposite_endpoint_position_jump": abs(reverse_start - current),
                    "retarget_from_current_value_position_jump": 0.0},
                    "limitations": ["One-dimensional linear example; velocity continuity and real UI state management still need design."]})

    event_s = .437
    quantized = {str(fps): {"display_frame_index": math.ceil(event_s * fps), "next_frame_delay_ms": (math.ceil(event_s * fps) / fps - event_s) * 1000}
                 for fps in (24, 30, 60, 120)}
    results.append({"id": "frame-rate-quantization", "analysis_kind": "deterministic", "parameters": {"event_time_s": event_s, "fps": [24, 30, 60, 120]},
                    "result": quantized, "limitations": ["Ideal frame-boundary math; actual frame pacing, sync and input latency must be measured on hardware."]})

    loop_position, loop_velocity = {"matched": 0.0, "unmatched": 18.0}, {"matched": 0.0, "unmatched": 0.42}
    results.append({"id": "loop-seam", "analysis_kind": "deterministic", "parameters": {"units": "px and px/frame", "examples": ["closed path", "drift path"]},
                    "result": {"position_endpoint_delta": loop_position, "velocity_endpoint_delta": loop_velocity},
                    "limitations": ["Numbers show value/velocity mismatch only; rendered seam can still differ in color, phase, texture or motion blur."]})

    particle_cases = {str(n): {str(fps): n * fps * 5 for fps in (30, 60, 120)} for n in (100, 500, 2000, 10000)}
    results.append({"id": "particle-complexity", "analysis_kind": "estimate", "parameters": {"particles": [100, 500, 2000, 10000], "fps": [30, 60, 120], "duration_s": 5},
                    "result": {"particle_updates_estimate": particle_cases},
                    "limitations": ["Update count is an operation-count proxy, not a CPU/GPU benchmark; it excludes overdraw, batching, shaders and memory traffic."]})

    props = {"left": "layout-affecting", "width": "layout-affecting", "transform.translate": "transform/compositing candidate", "opacity": "compositing candidate"}
    results.append({"id": "layout-vs-transform", "analysis_kind": "heuristic", "parameters": {"properties": list(props)}, "result": props,
                    "limitations": ["Candidate classification only; browser/engine profiler determines actual pipeline and cost."]})

    w, h, fps, seconds = 1920, 1080, 30, 5
    formats = {"raw_rgba": w * h * 4 * fps * seconds, "h264_constant_bitrate_8mbps": 8_000_000 * seconds / 8,
               "webp_or_lottie": None}
    results.append({"id": "format-and-compression-estimates", "analysis_kind": "estimate", "parameters": {"resolution": [w, h], "fps": fps,
                    "duration_s": seconds, "assumed_bitrate_bps": 8_000_000}, "result": formats,
                    "limitations": ["No encoder ran; compressed size and visual fidelity depend on content, settings, codec and renderer. Null means no stable generic model."]})

    reduced = {"normal": {"translate_x": [0, 520], "duration_ms": 640}, "reduced": {"translate_x": [520, 520], "duration_ms": 0,
               "preserved_feedback": "immediate outline/state change"}}
    results.append({"id": "reduced-motion-alternative", "analysis_kind": "deterministic", "parameters": {"scene": "position reveal"},
                    "result": reduced, "limitations": ["Illustrative mapping; inspect the actual meaning, reading order and platform behavior."]})

    family = motionkit.family_report(motionkit.read_json(ROOT / "examples" / "brand-family.json"))
    results.append({"id": "family-consistency", "analysis_kind": "heuristic", "parameters": {"source": "examples/brand-family.json"},
                    "result": family["metrics"], "limitations": family["limitations"]})

    return {"schema_version": "1.0.0", "experiment_suite": "motion-design-baselines", "seed": seed,
            "environment": {"python": sys.version.split()[0], "implementation": platform.python_implementation(),
                            "platform": platform.platform(), "machine": platform.machine()},
            "assumptions": ["All simulations use explicit parameters and do not represent real rendering benchmarks.",
                            "Results include no third-party assets or external network data."], "results": results}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", help="write report JSON to a file; prints to stdout otherwise")
    args = parser.parse_args()
    report = run()
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
