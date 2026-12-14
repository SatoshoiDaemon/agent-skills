"""FFmpeg/ffprobe adapters for local media analysis, extraction, preview, and QC."""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

from common import ToolError, emit_json, optional_module, require_program, run_checked


def probe(path: Path, count_frames: bool = False) -> dict[str, Any]:
    ffprobe = require_program("ffprobe", "inspect media streams and timing")
    if not path.is_file():
        raise ToolError(f"media file does not exist: {path}")
    cmd = [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json"]
    if count_frames:
        cmd.insert(3, "-count_frames")
    data = json.loads(run_checked([*cmd, str(path)], purpose=f"probe {path}").stdout)
    streams = []
    for stream in data.get("streams", []):
        rate = stream.get("avg_frame_rate") or stream.get("r_frame_rate")
        try:
            rate_num = float(Fraction(rate)) if rate and rate != "0/0" else None
        except (ValueError, ZeroDivisionError):
            rate_num = None
        streams.append({"index": stream.get("index"), "type": stream.get("codec_type"), "codec": stream.get("codec_name"),
                        "profile": stream.get("profile"), "width": stream.get("width"), "height": stream.get("height"),
                        "pixel_format": stream.get("pix_fmt"), "avg_frame_rate": rate, "avg_frame_rate_decimal": rate_num,
                        "time_base": stream.get("time_base"), "duration_seconds": _float_or_none(stream.get("duration")),
                        "frames": stream.get("nb_read_frames", stream.get("nb_frames")), "sample_rate": stream.get("sample_rate"),
                        "channels": stream.get("channels"), "channel_layout": stream.get("channel_layout"), "sample_format": stream.get("sample_fmt")})
    fmt = data.get("format", {})
    return {"file": str(path), "container": fmt.get("format_name"), "duration_seconds": _float_or_none(fmt.get("duration")),
            "size_bytes": _int_or_none(fmt.get("size")), "bit_rate": _int_or_none(fmt.get("bit_rate")), "streams": streams,
            "video_streams": sum(1 for s in streams if s["type"] == "video"), "audio_streams": sum(1 for s in streams if s["type"] == "audio")}


def _float_or_none(value: Any) -> float | None:
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def _int_or_none(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def extract_frame(path: Path, timestamp: float, out: Path, width: int | None = None) -> dict[str, Any]:
    ffmpeg = require_program("ffmpeg", "extract a representative frame")
    if timestamp < 0:
        raise ToolError("timestamp must be non-negative")
    out.parent.mkdir(parents=True, exist_ok=True)
    vf = f"scale={width}:-2:force_original_aspect_ratio=decrease" if width else "null"
    run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-i", str(path), "-ss", f"{timestamp:.9f}", "-frames:v", "1", "-vf", vf, str(out)], purpose=f"extract frame at {timestamp}s")
    if not out.exists() or out.stat().st_size == 0:
        raise ToolError(f"no frame was written at {timestamp:.3f}s; verify the timestamp is inside the video")
    return {"input": str(path), "timestamp_seconds": timestamp, "output": str(out), "size_bytes": out.stat().st_size}


def extract_frames(path: Path, out_dir: Path, fps: float, start: float = 0, duration: float | None = None, max_frames: int = 1000) -> dict[str, Any]:
    ffmpeg = require_program("ffmpeg", "extract a frame sequence")
    if fps <= 0 or fps > 120 or start < 0 or (duration is not None and duration <= 0):
        raise ToolError("fps must be (0, 120], start must be non-negative, and duration must be positive")
    out_dir.mkdir(parents=True, exist_ok=True)
    pattern = out_dir / "frame_%06d.png"
    cmd = [ffmpeg, "-y", "-hide_banner", "-v", "error", "-ss", str(start), "-i", str(path)]
    if duration is not None:
        cmd += ["-t", str(duration)]
    cmd += ["-vf", f"fps={fps:.9f}", "-frames:v", str(max_frames), str(pattern)]
    run_checked(cmd, purpose="extract a sampled frame sequence")
    count = len(list(out_dir.glob("frame_*.png")))
    if count == 0:
        raise ToolError("frame extraction produced no files")
    return {"input": str(path), "output_directory": str(out_dir), "fps": fps, "frames": count, "max_frames": max_frames,
            "timestamps": "output frames are evenly sampled from the requested start and duration"}


def contact_sheet(path: Path, out: Path, interval: float = 1.0, columns: int = 5, cell_width: int = 320, cell_height: int = 180, max_frames: int = 50) -> dict[str, Any]:
    ffmpeg = require_program("ffmpeg", "create a video contact sheet")
    if interval <= 0 or columns < 1 or columns > 12 or max_frames < 1:
        raise ToolError("interval must be positive, columns 1..12, and max_frames positive")
    rows = max(1, math.ceil(max_frames / columns))
    vf = f"fps=1/{interval:.6f},scale={cell_width}:{cell_height}:force_original_aspect_ratio=decrease,pad={cell_width}:{cell_height}:(ow-iw)/2:(oh-ih)/2,tile={columns}x{rows}"
    out.parent.mkdir(parents=True, exist_ok=True)
    run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-i", str(path), "-vf", vf, "-frames:v", "1", str(out)], purpose="render a contact sheet")
    return {"input": str(path), "output": str(out), "interval_seconds": interval, "columns": columns, "rows": rows,
            "cell": [cell_width, cell_height], "max_frames": max_frames, "note": "contact sheet has no embedded timestamp labels; see sampled interval and source duration"}


def _run_filter(path: Path, vf: str, timeout: int | None = None) -> str:
    ffmpeg = require_program("ffmpeg", "analyze decoded video frames")
    result = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-v", "info", "-i", str(path), "-an", "-vf", vf, "-f", "null", "-"], capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise ToolError(f"FFmpeg filter failed: {result.stderr[-1400:]}")
    return result.stderr


def _scene_cuts(path: Path, threshold: float = 0.35) -> list[dict[str, Any]]:
    log = _run_filter(path, f"select='gt(scene,{threshold})',showinfo")
    cuts = []
    for line in log.splitlines():
        if "showinfo" not in line or "pts_time:" not in line:
            continue
        time_match = re.search(r"pts_time:([\d.]+)", line)
        if time_match:
            cuts.append({"time_seconds": float(time_match.group(1)), "evidence": "FFmpeg scene-score select filter", "threshold": threshold})
    return cuts


def _black_freeze(path: Path, black_duration: float, freeze_duration: float, video_duration: float | None = None) -> dict[str, list[dict[str, Any]]]:
    log = _run_filter(path, f"blackdetect=d={black_duration}:pix_th=0.10,freezedetect=n=-50dB:d={freeze_duration}")
    black: list[dict[str, Any]] = []
    pending_start: float | None = None
    pending_duration: float | None = None
    freezes: list[dict[str, Any]] = []
    for line in log.splitlines():
        if "black_start:" in line:
            match = re.search(r"black_start:([\d.]+).*?black_end:([\d.]+).*?black_duration:([\d.]+)", line)
            if match:
                black.append({"start_seconds": float(match.group(1)), "end_seconds": float(match.group(2)), "duration_seconds": float(match.group(3)), "evidence": "FFmpeg blackdetect"})
        if "freeze_start:" in line:
            match = re.search(r"freeze_start:\s*([\d.]+)", line)
            if match:
                pending_start = float(match.group(1))
        if "freeze_duration:" in line:
            match = re.search(r"freeze_duration:\s*([\d.]+)", line)
            if match:
                pending_duration = float(match.group(1))
        if "freeze_end:" in line:
            match = re.search(r"freeze_end:\s*([\d.]+)", line)
            if match:
                end = float(match.group(1))
                duration = pending_duration or 0.0
                start = pending_start if pending_start is not None else end - duration
                freezes.append({"start_seconds": start, "end_seconds": end, "duration_seconds": duration, "evidence": "FFmpeg freezedetect", "threshold": "-50 dB mean pixel difference"})
                pending_start, pending_duration = None, None
    # freezedetect may end at EOF without emitting freeze_end metadata.
    if pending_start is not None and video_duration is not None and video_duration - pending_start >= freeze_duration:
        duration = video_duration - pending_start
        freezes.append({"start_seconds": pending_start, "end_seconds": video_duration, "duration_seconds": duration,
                        "evidence": "FFmpeg freezedetect freeze_start at end of decoded stream", "threshold": "-50 dB mean pixel difference"})
    return {"black_intervals": black, "low_change_intervals": freezes}


def _frame_hashes(path: Path, duration: float | None = None) -> dict[str, Any]:
    ffmpeg = require_program("ffmpeg", "measure exact duplicate decoded frames")
    result = run_checked([ffmpeg, "-hide_banner", "-v", "error", "-i", str(path), "-map", "0:v:0", "-f", "framemd5", "-"], purpose="hash decoded frames")
    rows = []
    for line in result.stdout.splitlines():
        if not line or line.startswith("#"):
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) >= 6:
            rows.append((parts[2], parts[-1]))
    if not rows:
        return {"decoded_frames": 0, "adjacent_exact_duplicates": 0, "unique_run_count": 0, "evidence": "FFmpeg framemd5"}
    run_lengths: list[int] = []
    run_length = 1
    for a, b in zip(rows, rows[1:]):
        if a[1] == b[1]:
            run_length += 1
        else:
            run_lengths.append(run_length)
            run_length = 1
    run_lengths.append(run_length)
    duplicate = sum(length - 1 for length in run_lengths)
    runs = len(rows) - duplicate
    rate = runs / duration if duration and duration > 0 else None
    return {"decoded_frames": len(rows), "adjacent_exact_duplicates": duplicate, "unique_run_count": runs,
            "duplicate_fraction": duplicate / len(rows), "frame_hashes": "omitted", "evidence": "adjacent exact hashes of decoded frame pixels",
            "run_length_histogram": {str(length): run_lengths.count(length) for length in sorted(set(run_lengths))},
            "dominant_run_length_frames": max(set(run_lengths), key=run_lengths.count),
            "exact_change_rate_proxy_hz": round(rate, 4) if rate is not None else None,
            "interpretation_limit": "exact repeats may be intentional holds; this is a run-length/update-rate proxy, not a cadence diagnosis; near-duplicates, VFR timestamps, and cadence phase require visual/context review"}


def _load_flow_dependencies():
    cv2_info = optional_module("cv2")
    np_info = optional_module("numpy")
    if not cv2_info["available"] or not np_info["available"]:
        missing = ", ".join(name for name, info in (("opencv-python", cv2_info), ("numpy", np_info)) if not info["available"])
        raise ToolError(f"optical-flow analysis requires optional {missing}; install them separately and retry")
    import cv2
    import numpy as np
    return cv2, np


def analyze_optical_flow(path: Path, sample_fps: float = 6.0, max_frames: int = 180, width: int = 320) -> dict[str, Any]:
    """Estimate dense optical flow on bounded, evenly sampled grayscale frames.

    Values describe image-plane displacement between samples, not recovered camera
    motion or the implementation technique used to create the source.
    """
    if not path.is_file():
        raise ToolError(f"media file does not exist: {path}")
    if not math.isfinite(sample_fps) or not 0 < sample_fps <= 60 or not 2 <= max_frames <= 500 or width < 32:
        raise ToolError("optical flow requires sample-fps in (0, 60], max-frames in 2..500, and width >= 32")
    cv2, np = _load_flow_dependencies()
    ffmpeg = require_program("ffmpeg", "sample frames for optical-flow analysis")
    with tempfile.TemporaryDirectory(prefix="motion-flow-") as tmp:
        directory = Path(tmp)
        pattern = directory / "frame_%06d.png"
        vf = f"fps={sample_fps:.9f},scale={width}:-2:force_original_aspect_ratio=decrease:flags=area,format=gray"
        run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-i", str(path), "-an", "-vf", vf,
                     "-frames:v", str(max_frames), str(pattern)], purpose="sample video frames for optical-flow analysis")
        frames = sorted(directory.glob("frame_*.png"))
        if len(frames) < 2:
            raise ToolError("optical-flow analysis needs at least two decodable sampled frames")
        decoded = [cv2.imread(str(frame), cv2.IMREAD_GRAYSCALE) for frame in frames]
        if any(frame is None for frame in decoded):
            raise ToolError("OpenCV could not decode one of the FFmpeg-sampled grayscale frames")
        rows = []
        all_magnitudes = []
        scene_like = 0
        for index, (previous, current) in enumerate(zip(decoded, decoded[1:])):
            appearance_delta = float(np.mean(cv2.absdiff(previous, current)))
            timestamp = (index + 1) / sample_fps
            if appearance_delta >= 40:
                scene_like += 1
                rows.append({"sample_time_seconds": round(timestamp, 6), "mean_absolute_luma_delta_0_255": round(appearance_delta, 3),
                             "scene_change_like_pair": True, "flow": None,
                             "note": "pair excluded from aggregate flow by a conservative appearance-change heuristic"})
                continue
            flow = cv2.calcOpticalFlowFarneback(previous, current, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            magnitude, angle = cv2.cartToPolar(flow[..., 0], flow[..., 1], angleInDegrees=True)
            mean_mag = float(np.mean(magnitude))
            p95_mag = float(np.percentile(magnitude, 95))
            mean_x = float(np.mean(flow[..., 0]))
            mean_y = float(np.mean(flow[..., 1]))
            direction = math.degrees(math.atan2(mean_y, mean_x)) if abs(mean_x) + abs(mean_y) > 1e-9 else None
            all_magnitudes.append(mean_mag)
            rows.append({"sample_time_seconds": round(timestamp, 6), "mean_absolute_luma_delta_0_255": round(appearance_delta, 3),
                         "scene_change_like_pair": False, "flow": {"mean_displacement_pixels_per_sample": round(mean_mag, 4),
                         "p95_displacement_pixels_per_sample": round(p95_mag, 4), "mean_vector_x_pixels": round(mean_x, 4),
                         "mean_vector_y_pixels": round(mean_y, 4), "mean_vector_direction_degrees": round(direction, 3) if direction is not None else None}})
    return {"analysis_kind": "measured dense optical-flow estimate on sampled grayscale images",
            "method": "OpenCV Farneback dense optical flow; FFmpeg fps filter samples frames before analysis",
            "sample_fps": sample_fps, "sample_interval_seconds": 1 / sample_fps, "sampled_frames": len(frames),
            "analyzed_pairs": len(rows), "scene_change_like_pairs_excluded": scene_like,
            "aggregate_mean_displacement_pixels_per_sample": round(statistics.fmean(all_magnitudes), 4) if all_magnitudes else None,
            "aggregate_median_displacement_pixels_per_sample": round(statistics.median(all_magnitudes), 4) if all_magnitudes else None,
            "pairs": rows,
            "limitations": ["pixel displacement is tied to the sampled image scale and interval", "flow is ambiguous under occlusion, motion blur, lighting changes, texture loss, and scene cuts", "the scene-change exclusion is heuristic", "sample timestamps are nominal CFR intervals and do not preserve per-frame VFR presentation timestamps", "image-plane flow does not prove whether motion came from camera, object, compositing, or a specific tool"]}


def _sample_image_stats(path: Path, interval: float = 1.0, maximum: int = 100) -> dict[str, Any]:
    ffmpeg = require_program("ffmpeg", "measure sampled image brightness, contrast, and palette")
    meta = probe(path)
    duration = meta.get("duration_seconds") or 1.0
    effective_interval = max(interval, duration / maximum)
    result = subprocess.run([ffmpeg, "-hide_banner", "-v", "error", "-i", str(path), "-vf", f"fps=1/{effective_interval:.9f},scale=64:64:flags=area,format=rgb24", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"], capture_output=True, check=False)
    if result.returncode:
        raise ToolError(f"FFmpeg pixel sampling failed: {result.stderr.decode(errors='replace')[-1000:]}")
    frame_bytes = 64 * 64 * 3
    frames = [result.stdout[i:i + frame_bytes] for i in range(0, len(result.stdout) - frame_bytes + 1, frame_bytes)]
    reports = []
    for i, frame in enumerate(frames):
        luminance: list[float] = []
        bins: dict[str, int] = {}
        for p in range(0, len(frame), 3):
            r, g, b = frame[p], frame[p + 1], frame[p + 2]
            luminance.append(0.2126 * r + 0.7152 * g + 0.0722 * b)
            color = f"#{r >> 4:x}{g >> 4:x}{b >> 4:x}"
            bins[color] = bins.get(color, 0) + 1
        reports.append({"sample_time_seconds": round(i * effective_interval, 3), "mean_luma_0_255": round(statistics.fmean(luminance), 2),
                        "luma_stddev": round(statistics.pstdev(luminance), 2), "dominant_quantized_colors": sorted(bins.items(), key=lambda x: x[1], reverse=True)[:6]})
    return {"samples": reports, "sampling_interval_seconds": effective_interval,
            "analysis_kind": "measured from downscaled 64x64 samples", "limitations": ["downscaling hides fine texture", "quantized colors are a compact palette cue, not color-managed sampling"]}


def analyze(path: Path, threshold: float = 0.35, black_duration: float = 0.1, freeze_duration: float = 2.0, cadence: bool = True,
            optical_flow: bool = False, flow_sample_fps: float = 6.0, flow_max_frames: int = 180) -> dict[str, Any]:
    info = probe(path, count_frames=False)
    scenes = _scene_cuts(path, threshold)
    anomalies = _black_freeze(path, black_duration, freeze_duration, info.get("duration_seconds"))
    visual = _sample_image_stats(path)
    repeats = _frame_hashes(path, info.get("duration_seconds")) if cadence else {"skipped": True, "reason": "--skip-cadence"}
    flow_report = analyze_optical_flow(path, flow_sample_fps, flow_max_frames) if optical_flow else {"skipped": True, "reason": "enable with --optical-flow; requires optional OpenCV and NumPy"}
    audio_report = None
    if info["audio_streams"]:
        try:
            from audio_tool import analyze_audio
            audio_report = analyze_audio(path)
        except (ToolError, ImportError) as exc:
            audio_report = {"unavailable": str(exc)}
    duration = info.get("duration_seconds")
    return {"analysis_kind": "mixed: measured media metadata plus heuristic detectors", "media": info,
            "scene_changes": scenes, "black_and_freeze_detection": anomalies,
            "cadence": repeats, "optical_flow": flow_report, "visual_samples": visual, "audio": audio_report,
            "summary": {"scene_count_estimate": len(scenes) + 1, "black_interval_count": len(anomalies["black_intervals"]),
                        "low_change_interval_count": len(anomalies["low_change_intervals"]),
                        "observations": "scene and freeze thresholds detect candidates, not editorial errors"},
            "review_guidance": "For each finding, verify source frames and intention before assigning severity or correction."}


def compare_frames(first: Path, second: Path, times: list[float]) -> dict[str, Any]:
    ffmpeg = require_program("ffmpeg", "compare synchronized video frames")
    width, height = 128, 72
    reports = []
    for t in times:
        if t < 0:
            raise ToolError("comparison timestamps must be non-negative")
        arrays = []
        for path in (first, second):
            result = subprocess.run([ffmpeg, "-hide_banner", "-v", "error", "-ss", str(t), "-i", str(path), "-frames:v", "1", "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2", "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"], capture_output=True)
            if result.returncode or len(result.stdout) != width * height * 3:
                raise ToolError(f"could not decode a comparison frame at {t:.3f}s from {path}")
            arrays.append(result.stdout)
        diffs = [abs(a - b) for a, b in zip(arrays[0], arrays[1])]
        mae = sum(diffs) / len(diffs)
        reports.append({"timestamp_seconds": t, "mean_absolute_rgb_difference_0_255": round(mae, 4),
                        "normalized_pixel_similarity_estimate": round(1 - mae / 255, 6),
                        "warning": "normalized MAE is not SSIM and does not judge perceptual or creative equivalence"})
    return {"analysis_kind": "measured pixel comparison at shared timestamps", "first": str(first), "second": str(second), "samples": reports}


def validate_export(path: Path, expected: dict[str, Any], tolerance: float = 0.05) -> dict[str, Any]:
    info = probe(path)
    checks = []
    video = next((s for s in info["streams"] if s["type"] == "video"), None)
    audio = next((s for s in info["streams"] if s["type"] == "audio"), None)
    def check(name: str, actual: Any, want: Any, ok: bool, tolerance_note: str = "") -> None:
        checks.append({"name": name, "actual": actual, "expected": want, "pass": bool(ok), "tolerance": tolerance_note})
    if "width" in expected: check("width", video and video["width"], expected["width"], bool(video and video["width"] == expected["width"]))
    if "height" in expected: check("height", video and video["height"], expected["height"], bool(video and video["height"] == expected["height"]))
    if "fps" in expected:
        actual = video and video["avg_frame_rate_decimal"]
        check("fps", actual, expected["fps"], bool(actual is not None and abs(actual - expected["fps"]) <= float(expected.get("fps_tolerance", 0.01))), f"±{expected.get('fps_tolerance',0.01)} fps")
    if "duration_seconds" in expected:
        actual = info["duration_seconds"]
        check("duration_seconds", actual, expected["duration_seconds"], bool(actual is not None and abs(actual - expected["duration_seconds"]) <= tolerance), f"±{tolerance}s")
    if "video_codec" in expected: check("video_codec", video and video["codec"], expected["video_codec"], bool(video and video["codec"] == expected["video_codec"]))
    if "audio_codec" in expected: check("audio_codec", audio and audio["codec"], expected["audio_codec"], bool(audio and audio["codec"] == expected["audio_codec"]))
    if "has_audio" in expected: check("has_audio", bool(audio), expected["has_audio"], bool(audio) == bool(expected["has_audio"]))
    if "has_alpha" in expected:
        pix = (video or {}).get("pixel_format") or ""
        actual = pix.startswith("yuva") or pix.startswith(("rgba", "bgra", "argb", "abgr"))
        check("has_alpha", actual, expected["has_alpha"], actual == bool(expected["has_alpha"]), "pixel format signals alpha; decoded alpha should also be inspected")
    failed = [c for c in checks if not c["pass"]]
    return {"valid": not failed, "file": str(path), "checks": checks, "failed_check_count": len(failed), "probe": info,
            "limitations": ["metadata checks do not establish visual quality", "alpha metadata does not prove transparent pixels are preserved by every player"]}


def make_proxy(path: Path, output: Path, width: int, crf: int, keep_audio: bool = True) -> dict[str, Any]:
    ffmpeg = require_program("ffmpeg", "encode a review proxy")
    if width < 16 or crf < 0 or crf > 51:
        raise ToolError("proxy width must be at least 16 px and CRF must be in 0..51")
    output.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg, "-y", "-hide_banner", "-v", "error", "-i", str(path), "-vf", f"scale={width}:-2:force_original_aspect_ratio=decrease", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf)]
    cmd += ["-c:a", "aac", "-b:a", "96k"] if keep_audio else ["-an"]
    cmd += ["-movflags", "+faststart", str(output)]
    run_checked(cmd, purpose="encode a media proxy")
    return {"input": str(path), "output": str(output), "width_limit": width, "crf": crf, "audio": keep_audio, "note": "review proxy; do not substitute for a delivery master"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inspect, analyze, extract, compare, and validate media with FFmpeg")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("probe", help="inspect streams, codecs, FPS, duration, channels, and pixel format")
    p.add_argument("input"); p.add_argument("--count-frames", action="store_true"); p.add_argument("--out")
    p.set_defaults(func=lambda a: emit_json(probe(Path(a.input), a.count_frames), a.out))
    a = sub.add_parser("analyze", help="detect cuts, black/frozen intervals, cadence repeats, palettes, luma and audio events")
    a.add_argument("input"); a.add_argument("--scene-threshold", type=float, default=0.35); a.add_argument("--black-duration", type=float, default=0.1); a.add_argument("--freeze-duration", type=float, default=2.0); a.add_argument("--skip-cadence", action="store_true"); a.add_argument("--optical-flow", action="store_true", help="estimate dense flow using optional OpenCV+NumPy"); a.add_argument("--flow-sample-fps", type=float, default=6.0); a.add_argument("--flow-max-frames", type=int, default=180); a.add_argument("--out")
    a.set_defaults(func=lambda x: emit_json(analyze(Path(x.input), x.scene_threshold, x.black_duration, x.freeze_duration, not x.skip_cadence, x.optical_flow, x.flow_sample_fps, x.flow_max_frames), x.out))
    f = sub.add_parser("frame", help="extract one frame at an exact timestamp")
    f.add_argument("input"); f.add_argument("timestamp", type=float); f.add_argument("output"); f.add_argument("--width", type=int); f.add_argument("--out")
    f.set_defaults(func=lambda x: emit_json(extract_frame(Path(x.input), x.timestamp, Path(x.output), x.width), x.out))
    fs = sub.add_parser("frames", help="extract a sampled numbered sequence")
    fs.add_argument("input"); fs.add_argument("output_dir"); fs.add_argument("--fps", type=float, required=True); fs.add_argument("--start", type=float, default=0); fs.add_argument("--duration", type=float); fs.add_argument("--max-frames", type=int, default=1000); fs.add_argument("--out")
    fs.set_defaults(func=lambda x: emit_json(extract_frames(Path(x.input), Path(x.output_dir), x.fps, x.start, x.duration, x.max_frames), x.out))
    cs = sub.add_parser("contact-sheet", help="create an evenly sampled video contact sheet")
    cs.add_argument("input"); cs.add_argument("output"); cs.add_argument("--interval", type=float, default=1); cs.add_argument("--columns", type=int, default=5); cs.add_argument("--cell-width", type=int, default=320); cs.add_argument("--cell-height", type=int, default=180); cs.add_argument("--max-frames", type=int, default=50); cs.add_argument("--out")
    cs.set_defaults(func=lambda x: emit_json(contact_sheet(Path(x.input), Path(x.output), x.interval, x.columns, x.cell_width, x.cell_height, x.max_frames), x.out))
    v = sub.add_parser("validate", help="check a rendered file against an expectation JSON")
    v.add_argument("input"); v.add_argument("--expect", required=True); v.add_argument("--duration-tolerance", type=float, default=0.05); v.add_argument("--out")
    def do_validate(x):
        report = validate_export(Path(x.input), json.loads(Path(x.expect).read_text(encoding="utf-8")), x.duration_tolerance)
        emit_json(report, x.out)
        return 0 if report["valid"] else 1
    v.set_defaults(func=do_validate)
    c = sub.add_parser("compare", help="compare two renders at the same timestamps")
    c.add_argument("first"); c.add_argument("second"); c.add_argument("--time", type=float, action="append", required=True); c.add_argument("--out")
    c.set_defaults(func=lambda x: emit_json(compare_frames(Path(x.first), Path(x.second), x.time), x.out))
    proxy = sub.add_parser("proxy", help="make an H.264 review proxy")
    proxy.add_argument("input"); proxy.add_argument("output"); proxy.add_argument("--width", type=int, default=960); proxy.add_argument("--crf", type=int, default=24); proxy.add_argument("--no-audio", action="store_true"); proxy.add_argument("--out")
    proxy.set_defaults(func=lambda x: emit_json(make_proxy(Path(x.input), Path(x.output), x.width, x.crf, not x.no_audio), x.out))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = args.func(args)
    return result if isinstance(result, int) else 0


if __name__ == "__main__":
    from common import finish_cli
    raise SystemExit(finish_cli(main))
