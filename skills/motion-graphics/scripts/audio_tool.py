"""Reproducible cue-sheet synthesis and audio diagnostics using Python and FFmpeg."""

from __future__ import annotations

import argparse
import array
import json
import math
import random
import re
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

from common import ToolError, emit_json, require_program, run_checked


BUILDERS = {"whoosh", "thud", "paper-rip", "brass-clank", "pop", "pen-scratch", "paper-crinkle", "shutter", "stamp-slam", "marker-slash", "typewriter", "page-flip", "zipper"}


def _event_samples(kind: str, n: int, sample_rate: int, seed: int, event: dict[str, Any]) -> list[float]:
    rng = random.Random(seed)
    duration = n / sample_rate
    out: list[float] = []
    freq = float(event.get("frequency_hz", 520.0))
    start = float(event.get("frequency_start_hz", 180.0))
    end = float(event.get("frequency_end_hz", 1400.0))
    for i in range(n):
        t = i / sample_rate
        p = i / max(1, n - 1)
        envelope = max(0.0, math.sin(math.pi * p)) ** 1.2
        noise = rng.uniform(-1.0, 1.0)
        if kind in {"whoosh", "paper-rip", "paper-crinkle", "pen-scratch", "marker-slash", "zipper"}:
            body = noise
            if kind == "whoosh":
                f = start + (end - start) * p
                body = noise * 0.62 + math.sin(2 * math.pi * f * t) * 0.38
                envelope = max(0.0, math.sin(math.pi * p)) ** 1.6
            elif kind == "paper-rip":
                envelope *= (0.6 + 0.4 * math.sin(2 * math.pi * (16 + 30 * p) * t) ** 2)
            elif kind == "paper-crinkle":
                envelope *= (0.12 + 0.88 * (1.0 if rng.random() > 0.80 else 0.15))
            elif kind in {"pen-scratch", "marker-slash"}:
                carrier = 3400.0 if kind == "pen-scratch" else 2200.0
                body = noise * 0.6 + math.sin(2 * math.pi * carrier * t) * 0.4
                envelope *= (0.35 + 0.65 * math.sin(2 * math.pi * 12 * t) ** 2)
            elif kind == "zipper":
                rate = 130 + 170 * p
                body *= 0.25 + 0.75 * (1 if math.sin(2 * math.pi * rate * t) > 0.4 else 0)
        elif kind in {"thud", "stamp-slam"}:
            f = 145 * math.exp(-t * 12) + 38
            body = math.sin(2 * math.pi * f * t) * math.exp(-t * 10) + noise * math.exp(-t * 55) * 0.28
            if kind == "stamp-slam":
                body += math.sin(2 * math.pi * 2100 * t) * math.exp(-t * 100) * 0.25
        elif kind == "brass-clank":
            body = sum(a * math.sin(2 * math.pi * f * t) * math.exp(-t * d) for f, a, d in [(612, 1, 7), (1294, .65, 10), (2185, .4, 14), (3410, .25, 19)])
            body += noise * math.exp(-t * 30) * .12
        elif kind in {"pop", "typewriter", "shutter"}:
            sweep = freq * (1 + 0.7 * math.exp(-t * 55))
            body = math.sin(2 * math.pi * sweep * t) * math.exp(-t * (52 if kind == "pop" else 125))
            if kind != "pop":
                body += noise * math.exp(-t * 115) * 0.5
        elif kind == "page-flip":
            body = noise * math.exp(-((p - .35) ** 2) / .025)
        else:
            body = noise
        out.append(body * envelope)
    return out


def synthesize(cues: dict[str, Any], out_path: Path, normalize_dbfs: float = -3.0) -> dict[str, Any]:
    duration = float(cues.get("duration", 12.0))
    rate = int(cues.get("sample_rate", 48000))
    events = cues.get("events", [])
    if not math.isfinite(duration) or not 0 < duration <= 300:
        raise ToolError("cue duration must be greater than 0 and at most 300 seconds")
    if not 8000 <= rate <= 192000:
        raise ToolError("sample_rate must be between 8000 and 192000 Hz")
    if not isinstance(events, list) or len(events) > 10000:
        raise ToolError("events must be an array containing at most 10000 events")
    if not -24 <= normalize_dbfs <= 0:
        raise ToolError("sample peak target must be between -24 and 0 dBFS")
    count = int(round(duration * rate))
    buffer = array.array("f", [0.0]) * count
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            raise ToolError(f"event {index} must be an object")
        kind = event.get("type")
        if kind not in BUILDERS:
            raise ToolError(f"event {index}: unsupported type {kind!r}; supported: {', '.join(sorted(BUILDERS))}")
        at = float(event.get("at", event.get("t", -1)))
        event_duration = float(event.get("duration", event.get("dur", 0.35)))
        gain = float(event.get("gain", 0.25))
        if not math.isfinite(at) or at < 0 or at > duration:
            raise ToolError(f"event {index}: at must be between 0 and cue duration")
        if not math.isfinite(event_duration) or not 0.005 <= event_duration <= 10:
            raise ToolError(f"event {index}: duration must be between 0.005 and 10 seconds")
        if not math.isfinite(gain) or not 0 <= gain <= 4:
            raise ToolError(f"event {index}: gain must be between 0 and 4")
        event_rate = min(int(event_duration * rate), count - int(at * rate))
        if event_rate <= 0:
            continue
        seed = int(event.get("seed", cues.get("seed", 1701))) + index
        samples = _event_samples(kind, event_rate, rate, seed, event)
        offset = int(at * rate)
        for j, sample in enumerate(samples):
            buffer[offset + j] += sample * gain
    raw_peak = max((abs(v) for v in buffer), default=0.0)
    target = 10 ** (normalize_dbfs / 20)
    scale = target / raw_peak if raw_peak > 0 else 1.0
    int_samples = array.array("h")
    for sample in buffer:
        value = max(-1.0, min(1.0, sample * scale))
        int_samples.append(int(round(value * 32767)))
    if sys.byteorder != "little":
        int_samples.byteswap()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(rate)
        writer.writeframes(int_samples.tobytes())
    return {"file": str(out_path), "duration_seconds": len(int_samples) / rate, "sample_rate": rate, "channels": 1,
            "events": len(events), "peak_normalization": "sample peak only", "target_sample_peak_dbfs": normalize_dbfs,
            "seed": cues.get("seed", 1701), "reproducible": True,
            "limitations": ["synthetic effects are design material, not recorded Foley", "sample-peak normalization does not measure LUFS or true peak"]}


def _ffmpeg_pcm(path: Path, rate: int):
    ffmpeg = require_program("ffmpeg", "decode audio for envelope and clipping analysis")
    proc = subprocess.Popen([ffmpeg, "-v", "error", "-i", str(path), "-map", "0:a:0", "-vn", "-ac", "1", "-ar", str(rate), "-f", "s16le", "pipe:1"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdout is not None and proc.stderr is not None
    window = max(1, rate // 10)
    pending = bytearray()
    sample_buffer: list[int] = []
    values: list[dict[str, float]] = []
    absolute_peak = 0
    clipped = 0
    sample_count = 0
    position = 0
    while True:
        block = proc.stdout.read(65536)
        if not block:
            break
        pending.extend(block)
        usable = len(pending) - (len(pending) % 2)
        if usable == 0:
            continue
        samples = struct.unpack("<" + "h" * (usable // 2), pending[:usable])
        del pending[:usable]
        sample_count += len(samples)
        absolute_peak = max(absolute_peak, max((abs(x) for x in samples), default=0))
        clipped += sum(1 for x in samples if abs(x) >= 32760)
        sample_buffer.extend(samples)
        while len(sample_buffer) >= window:
            chunk = sample_buffer[:window]
            del sample_buffer[:window]
            rms = math.sqrt(sum(x * x for x in chunk) / len(chunk)) / 32768
            peak = max(abs(x) for x in chunk) / 32768
            values.append({"time_seconds": position / rate, "rms_dbfs": 20 * math.log10(max(rms, 1e-8)), "peak_dbfs": 20 * math.log10(max(peak, 1e-8))})
            position += len(chunk)
    stderr = proc.stderr.read().decode("utf-8", errors="replace")
    code = proc.wait()
    proc.stdout.close()
    proc.stderr.close()
    if code:
        raise ToolError(f"FFmpeg could not decode audio from {path}: {stderr[-1000:]}")
    if sample_buffer:
        chunk = sample_buffer
        rms = math.sqrt(sum(x * x for x in chunk) / len(chunk)) / 32768
        peak = max(abs(x) for x in chunk) / 32768
        values.append({"time_seconds": position / rate, "rms_dbfs": 20 * math.log10(max(rms, 1e-8)), "peak_dbfs": 20 * math.log10(max(peak, 1e-8))})
    return sample_count, absolute_peak, clipped, values


def _measure_ebur128(path: Path) -> dict[str, Any]:
    ffmpeg = require_program("ffmpeg", "measure loudness and true peak")
    proc = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    text = proc.stderr
    if proc.returncode:
        raise ToolError(f"FFmpeg ebur128 failed: {text[-1200:]}")
    patterns = {"integrated_lufs": r"\bI:\s*(-?\d+(?:\.\d+)?)\s+LUFS", "loudness_range_lu": r"\bLRA:\s*(\d+(?:\.\d+)?)\s+LU", "true_peak_dbtp": r"\bPeak:\s*(-?\d+(?:\.\d+)?)\s+dBFS"}
    result: dict[str, Any] = {}
    for key, pattern in patterns.items():
        found = re.findall(pattern, text)
        result[key] = float(found[-1]) if found else None
    return result


def analyze_audio(path: Path, rate: int = 16000, silence_dbfs: float = -50.0) -> dict[str, Any]:
    if not path.is_file():
        raise ToolError(f"audio input does not exist: {path}")
    count, peak, clipped, envelope = _ffmpeg_pcm(path, rate)
    peak_dbfs = 20 * math.log10(max(peak / 32768, 1e-8))
    silence: list[dict[str, float]] = []
    start = None
    for i, point in enumerate(envelope + [{"rms_dbfs": 0.0, "time_seconds": count / rate}]):
        quiet = point["rms_dbfs"] <= silence_dbfs
        if quiet and start is None:
            start = point["time_seconds"]
        elif not quiet and start is not None:
            end = point["time_seconds"]
            if end - start >= 0.2:
                silence.append({"start_seconds": round(start, 3), "end_seconds": round(end, 3), "duration_seconds": round(end - start, 3)})
            start = None
    try:
        loudness = _measure_ebur128(path)
    except ToolError as exc:
        loudness = {"unavailable": str(exc)}
    return {"analysis_kind": "measured", "file": str(path), "sample_rate_for_envelope": rate, "duration_seconds": count / rate,
            "sample_peak_dbfs": peak_dbfs, "samples_at_or_near_full_scale": clipped,
            "integrated_loudness": loudness, "silence_intervals": silence, "envelope_100ms": envelope,
            "limitations": ["sample peak can be lower than inter-sample true peak", "silence detection is threshold-based and does not identify intentional pauses", "LUFS targets depend on the delivery specification"]}


def normalize_audio(path: Path, output: Path, target_lufs: float, true_peak_dbtp: float, lra_lu: float) -> dict[str, Any]:
    ffmpeg = require_program("ffmpeg", "normalize audio to a delivery target")
    if not path.is_file():
        raise ToolError(f"input does not exist: {path}")
    if not -70 <= target_lufs <= -5 or not -9 <= true_peak_dbtp <= 0 or not 1 <= lra_lu <= 20:
        raise ToolError("target LUFS must be -70..-5, true peak -9..0 dBTP, and LRA 1..20 LU")
    af = f"loudnorm=I={target_lufs}:TP={true_peak_dbtp}:LRA={lra_lu}:print_format=json"
    first = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", af, "-f", "null", "-"], capture_output=True, text=True)
    if first.returncode:
        raise ToolError(f"first-pass loudness scan failed: {first.stderr[-1000:]}")
    match = re.search(r"\{\s*\"input_i\".*?\}", first.stderr, re.S)
    if not match:
        raise ToolError("FFmpeg did not return loudnorm measurement JSON; check that its loudnorm filter is available")
    measured = json.loads(match.group(0))
    second_filter = (f"loudnorm=I={target_lufs}:TP={true_peak_dbtp}:LRA={lra_lu}:linear=true:"
                     f"measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
                     f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
                     f"offset={measured['target_offset']}:print_format=json")
    output.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run([ffmpeg, "-y", "-hide_banner", "-i", str(path), "-vn", "-af", second_filter, str(output)], capture_output=True, text=True)
    if result.returncode:
        raise ToolError(f"normalization render failed: {result.stderr[-1000:]}")
    return {"input": str(path), "output": str(output), "target_lufs": target_lufs, "true_peak_limit_dbtp": true_peak_dbtp, "lra_lu": lra_lu, "first_pass": measured,
            "note": "targets are delivery-specific; measurement and encoding can differ slightly; validate the rendered file again"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Synthesize and analyze sound cues")
    sub = parser.add_subparsers(dest="command", required=True)
    synth = sub.add_parser("synthesize", help="render a deterministic JSON cue sheet to mono PCM WAV")
    synth.add_argument("cue_sheet")
    synth.add_argument("output_wav")
    synth.add_argument("--sample-peak-dbfs", type=float, default=-3.0)
    synth.add_argument("--out")
    analysis = sub.add_parser("analyze", help="measure envelope, sample peak, silence, LUFS and true peak")
    analysis.add_argument("input")
    analysis.add_argument("--rate", type=int, default=16000)
    analysis.add_argument("--silence-dbfs", type=float, default=-50.0)
    analysis.add_argument("--out")
    norm = sub.add_parser("normalize", help="two-pass loudnorm to explicit delivery targets")
    norm.add_argument("input")
    norm.add_argument("output")
    norm.add_argument("--target-lufs", type=float, required=True)
    norm.add_argument("--true-peak-dbtp", type=float, default=-1.0)
    norm.add_argument("--lra-lu", type=float, default=11.0)
    norm.add_argument("--out")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "synthesize":
        cues = json.loads(Path(args.cue_sheet).read_text(encoding="utf-8"))
        emit_json(synthesize(cues, Path(args.output_wav), args.sample_peak_dbfs), args.out)
    elif args.command == "analyze":
        emit_json(analyze_audio(Path(args.input), args.rate, args.silence_dbfs), args.out)
    else:
        emit_json(normalize_audio(Path(args.input), Path(args.output), args.target_lufs, args.true_peak_dbtp, args.lra_lu), args.out)
    return 0


if __name__ == "__main__":
    from common import finish_cli
    raise SystemExit(finish_cli(main))
