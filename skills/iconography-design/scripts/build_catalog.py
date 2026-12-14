#!/usr/bin/env python3
"""Build the portable offline catalog for the bundled visual reference corpus."""

import argparse
import json
import re
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
LIBRARY = SKILL_ROOT / "library"
INDEX = LIBRARY / "index.json"


def words(value):
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(value))
    return [part.casefold() for part in re.findall(r"[\w+#.-]+", value, re.UNICODE) if part]


def read_json(path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return fallback


def emoji_metadata(root):
    rows = read_json(root / "emoji-reference/openmoji/openmoji.json", [])
    result = {}
    for row in rows if isinstance(rows, list) else []:
        code = str(row.get("hexcode", "")).upper().replace(" ", "")
        if not code:
            continue
        record = {
            "name": row.get("annotation", ""),
            "tags": words(row.get("tags", "")) + words(row.get("openmoji_tags", "")),
            "category": row.get("group", "emoji"),
            "subcategory": row.get("subgroups", ""),
            "emoji": row.get("emoji", ""),
        }
        result[code] = record
        result[code.replace("-FE0F", "")] = record
    return result


def source_info(path):
    parts = path.parts
    if parts[0] == "icon-reference":
        source = parts[1]
        license_name = {
            "lucide": "ISC",
            "phosphor": "MIT",
            "material-symbols": "Apache-2.0",
            "heroicons": "MIT",
            "tabler": "MIT",
            "radix": "MIT",
        }.get(source, "See source license")
        return source, "icon", license_name
    if parts[0] == "emoji-reference":
        source = parts[1]
        license_name = {
            "openmoji": "CC-BY-SA-4.0 (graphics)",
            "twemoji": "CC-BY-4.0 (graphics)",
            "fluent": "MIT (assets; upstream license)",
            "noto": "Apache-2.0 (most images; see upstream notes)",
        }.get(source, "See source license")
        return source, "emoji", license_name
    source = path.parts[1]
    if source == "game-icons":
        artist = path.parts[2].casefold() if len(path.parts) > 2 else ""
        license_name = "CC0-1.0 (artist folder)" if artist in {"viscious-speed", "zeromancer"} else "CC-BY-3.0 (artist folder)"
    else:
        license_name = "CC0-1.0"
    return source, "game-icon", license_name


def stable_unique(values):
    result = []
    seen = set()
    for value in values:
        value = str(value).strip()
        if value and value.casefold() not in seen:
            result.append(value)
            seen.add(value.casefold())
    return result


def build_records(root=LIBRARY):
    root = Path(root)
    emoji = emoji_metadata(root)
    tabler_aliases = read_json(root / "icon-reference/tabler/aliases.json", {})
    aliases_by_style = {}
    if isinstance(tabler_aliases, dict):
        for style_name, mapping in tabler_aliases.items():
            inverse = {}
            if isinstance(mapping, dict):
                for alias, canonical in mapping.items():
                    inverse.setdefault(str(canonical), []).append(str(alias))
            aliases_by_style[style_name] = inverse
    records = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".svg", ".png"}:
            continue
        rel = path.relative_to(root).as_posix()
        parts = Path(rel).parts
        source, kind, license_name = source_info(Path(rel))
        stem = path.stem
        style = ""
        variant = ""
        name = stem
        category = ""
        tags = []
        concepts = []
        family = source
        emoji_char = ""
        expression = ""

        if source == "lucide":
            name = stem
            metadata = read_json(root / "icon-reference/lucide/icons" / f"{stem}.json", {})
            tags.extend(metadata.get("tags", []))
            category = ", ".join(metadata.get("categories", [])) if isinstance(metadata.get("categories"), list) else ""
            concepts.extend(metadata.get("use-cases", []))
            style = "outline"
        elif source == "phosphor":
            style = parts[2]
            name = re.sub(r"-(thin|light|regular|bold|fill|duotone)$", "", stem)
            variant = style
        elif source == "tabler":
            style = parts[2]
            name = stem.removesuffix("-filled")
            variant = style
            tags.extend(aliases_by_style.get(style, {}).get(name, []))
        elif source == "heroicons":
            size = parts[2]
            style = parts[3]
            name = stem
            variant = f"{size}px {style}"
        elif source == "material-symbols":
            style = parts[2]
            name = stem
            variant = style
        elif source == "radix":
            style = "outline"
            name = stem
            variant = "15px"
        elif source == "game-icons":
            name = stem
            artist = parts[2]
            category = "game icon"
            tags.extend(words(stem.replace("-", " ")))
            family = "game-icons"
            variant = f"artist:{artist}"
        elif source == "kenney":
            name = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", stem)
            category = "game and interface icon"
            style = parts[-3] if len(parts) > 4 else "vector"
            variant = parts[-2] if len(parts) > 4 else "sprite-sheet"
            tags.extend(words(name))
        elif source == "openmoji":
            code = stem.upper()
            meta = emoji.get(code, {})
            name = meta.get("name") or f"emoji {code}"
            category = meta.get("category", "emoji")
            concepts.append(meta.get("subcategory", ""))
            emoji_char = meta.get("emoji", "")
            tags.extend(meta.get("tags", []))
            style = parts[2]
            variant = style
        elif source in {"twemoji", "noto"}:
            if source == "twemoji":
                code = stem.upper().replace("-", "-")
            else:
                code = stem.removeprefix("emoji_u").upper().replace("_", "-")
            meta = emoji.get(code, {}) or emoji.get(code.replace("-FE0F", ""), {})
            name = meta.get("name") or f"emoji {code}"
            category = meta.get("category", "emoji")
            concepts.append(meta.get("subcategory", ""))
            emoji_char = meta.get("emoji", "")
            tags.extend(meta.get("tags", []))
            if source == "noto" and str(meta.get("category", "")).casefold() == "flags":
                license_name = "Public domain or other exception (flag artwork; see upstream notice)"
            style = "color"
            variant = "svg"
        elif source == "fluent":
            # This corpus contains selected upstream names under assets/<name>/<style>/.
            try:
                i = parts.index("assets")
                name = parts[i + 1]
                tail = parts[i + 2:]
            except (ValueError, IndexError):
                tail = []
            metadata_path = root / "emoji-reference/fluent/assets" / name / "metadata.json"
            metadata = read_json(metadata_path, {})
            tags.extend(words(metadata.get("cldr", "")))
            tags.extend(words(metadata.get("keywords", [])))
            tags.extend(words(metadata.get("glyphAsUtfInEmoticons", [])))
            emoji_char = metadata.get("glyph", "")
            category = "emoji"
            style = tail[-2] if len(tail) > 1 else ""
            variant = tail[0] if len(tail) > 1 and tail[0] in {"Default", "Light", "Medium", "Dark", "Medium-Light", "Medium-Dark"} else ""
            if path.suffix.lower() == ".png":
                variant = (variant + " 3D").strip()
            tags.extend(words(name))

        tags.extend(words(name))
        tags.extend(words(category))
        concepts.extend(words(category))
        contexts = {"icon": ["interface", "toolbar", "menu", "control"],
                    "emoji": ["chat", "reaction", "emoji-picker"],
                    "game-icon": ["game", "hud", "inventory"]}[kind]
        combined = set(words(" ".join([name, category] + tags)))
        emotion_terms = {"happy", "joy", "laugh", "love", "sad", "crying", "anger", "angry", "fear", "afraid", "surprise", "surprised", "disgust", "worry", "worried", "relief", "sleepy", "neutral", "smug", "embarrassed", "confused", "thinking", "excited", "sadness", "happiness"}
        emotions = sorted(combined & emotion_terms) if kind == "emoji" else []
        expression = name if kind == "emoji" else ""
        records.append({
            "path": rel,
            "name": name,
            "source": source,
            "family": family,
            "type": kind,
            "category": category,
            "concepts": stable_unique(concepts),
            "function": stable_unique(concepts + tags),
            "context": contexts,
            "emotion": emotions,
            "expression": expression,
            "tags": stable_unique(tags),
            "style": style,
            "variant": variant,
            "license": license_name,
            "format": path.suffix.lower().lstrip("."),
            "emoji": emoji_char,
        })
    return records


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=LIBRARY, help="library directory (default: this skill's library)")
    parser.add_argument("--output", type=Path, default=INDEX, help="output JSON index")
    args = parser.parse_args(argv)
    records = build_records(args.root)
    data = {"schemaVersion": 1, "assetCount": len(records), "records": records}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Indexed {len(records):,} assets to {args.output}")
    sources = {}
    for record in records:
        sources[record["source"]] = sources.get(record["source"], 0) + 1
    for source, count in sorted(sources.items()):
        print(f"  {source}: {count:,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
