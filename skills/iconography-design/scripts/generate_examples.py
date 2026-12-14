#!/usr/bin/env python3
"""Generate the three original example families bundled with this skill."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "assets/examples"


FUNCTIONAL = {
    "home": '<path d="m3 10 9-7 9 7"/><path d="M5 9v12h14V9M9 21v-7h6v7"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/>',
    "filter": '<path d="M3 4h18l-7 8v7l-4 2v-9L3 4Z"/>',
    "inbox": '<path d="M4 4h16l1 11v5H3v-5L4 4Z"/><path d="M3.5 14h5l1.5 2h4l1.5-2h5"/>',
    "bookmark": '<path d="M6 3.5h12v17l-6-4-6 4v-17Z"/>',
    "edit": '<path d="M4 16.5V20h3.5L19 8.5 15.5 5 4 16.5Z"/><path d="m13.8 6.7 3.5 3.5M4 20h16"/>',
    "attach": '<path d="m8.5 12.5 6.8-6.8a3.5 3.5 0 0 1 5 5l-9 9a5 5 0 0 1-7-7l8.7-8.7"/><path d="m7 14 8.5-8.5"/>',
    "download": '<path d="M12 3v12m-5-5 5 5 5-5"/><path d="M4 17v4h16v-4"/>',
    "upload": '<path d="M12 16V4m-5 5 5-5 5 5"/><path d="M4 17v4h16v-4"/>',
    "share": '<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="m8.2 10.8 7.6-4.5m-7.6 7 7.6 4.5"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9.7 9a2.4 2.4 0 1 1 4.5 1.2c-.8 1.1-2.2 1.3-2.2 3.1M12 17.2v.1"/>',
    "close": '<path d="m6 6 12 12M18 6 6 18"/>',
}

GAME = {
    "ember-strike": '<path fill="#F27B4B" d="M33 5c3 12 13 14 13 28 0 12-8 22-19 22S8 47 8 36c0-8 5-15 13-20-1 8 2 11 5 13 4-8 5-15 7-24Z"/><path fill="#F5D27C" d="M30 29c2 6 8 8 8 15a11 11 0 0 1-22 0c0-5 3-9 7-12 0 5 2 7 4 8 2-4 2-7 3-11Z"/><path d="m9 57 46-46" stroke="#332541" stroke-width="3.5" stroke-linecap="round"/>',
    "frost-ward": '<path d="M32 7v50M10 19l44 26M10 45l44-26M24 13l8 6 8-6M24 51l8-6 8 6M12 28l8-1-1-8m33 9-8-1 1-8M12 36l8 1-1 8m33-9-8 1 1 8" stroke="#397786" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="32" cy="32" r="5" fill="#BDEAF0"/>',
    "thorn-bind": '<path fill="none" d="M11 52c5-17 13-4 21-19S43 20 53 10M11 52c9 3 12 8 17 7m-2-26-7-7 11 1m-1 13-9-3 5 9m11-24-1-10 7 8m4 6 9-4-4 10" stroke="#397347" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><path fill="#8BC97A" d="M12 51c-1-8 4-13 12-13-1 8-5 13-12 13Zm24-19c0-8 5-13 13-13-1 8-5 12-13 13Zm-9 25c0-7 4-11 11-12 0 7-4 11-11 12Z"/>',
    "tidal-mend": '<path fill="#6FC2D1" d="M7 42c8-15 16-15 25 0s17 15 25 0v11c-9 11-18 10-26-2S15 38 7 53V42Z"/><circle cx="44" cy="21" r="11" fill="#F4F3DD"/><path d="M44 15v12m-6-6h12" stroke="#397786" stroke-width="2.8" stroke-linecap="round"/>',
    "shadow-step": '<path fill="#555A9B" d="M8 46c8-3 12-9 16-21 2-7 6-11 12-12-1 8 4 13 13 16l8 3-5 9H28l-5 11H9l4-9-5 3Z"/><path d="M16 20 9 13m13 1-1-9m30 11 6-7" stroke="#A9A9E5" stroke-width="3" stroke-linecap="round"/><path d="M16 46h34" stroke="#28233A" stroke-width="3" stroke-linecap="round"/>',
    "arc-burst": '<path fill="#F6D276" d="m35 5-5 18 13-2-15 23 2-17-13 2 18-24Z"/><circle cx="15" cy="16" r="4" fill="#78C7E4"/><circle cx="50" cy="18" r="4" fill="#78C7E4"/><circle cx="15" cy="48" r="4" fill="#78C7E4"/><circle cx="51" cy="48" r="4" fill="#78C7E4"/><path d="m19 18 9 5m14-5-10 5M18 45l11-8m17 8-9-8" stroke="#6175B3" stroke-width="2.5"/>',
    "iron-bulwark": '<path fill="#9BA6B7" d="m32 6 22 8v16c0 14-8 23-22 29C18 53 10 44 10 30V14l22-8Z"/><path fill="#DCE2E8" d="M32 13 16 19v11c0 11 6 18 16 23V13Z"/><path d="M21 25h22v18H21zM26 20v5m12-5v5m-12 18v4m12-4v4" fill="none" stroke="#485364" stroke-width="3" stroke-linejoin="round"/>',
    "sun-lance": '<circle cx="32" cy="32" r="14" fill="#F5C84F"/><path d="M32 7v6m0 38v6M7 32h6m38 0h6M14 14l5 5m26 26 5 5m0-36-5 5M19 45l-5 5" stroke="#F5C84F" stroke-width="3.5" stroke-linecap="round"/><path d="M11 53 50 14m-9 0h9v9" stroke="#B95E47" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
}

EMOJI = {
    "joy": ('<path d="M38 57q6 8 12 0m28 0q6 8 12 0"/><path d="M43 76q21 27 42 0" fill="#EF9C7E" stroke="#31554B" stroke-width="3"/>', '<circle cx="31" cy="69" r="5" fill="#F4A99D" stroke="none"/><circle cx="97" cy="69" r="5" fill="#F4A99D" stroke="none"/>'),
    "laugh": ('<path d="M37 56q8 12 16 0m22 0q8 12 16 0"/><path d="M42 71q22-5 44 0 0 24-22 24T42 71Z" fill="#E97868"/><path d="M48 76h32" stroke="#FFF6E7" stroke-width="4"/>', '<path d="M28 49q-5-6-9 1m81-1q5-6 9 1" fill="none" stroke="#F4A99D" stroke-width="4"/>'),
    "sad": ('<path d="M38 58q6-4 12 1m28-1q6-5 12-1"/><path d="M47 88q17-19 34 0" fill="none" stroke="#31554B" stroke-width="5" stroke-linecap="round"/>', '<circle cx="31" cy="71" r="4" fill="#F4A99D" stroke="none"/><circle cx="97" cy="71" r="4" fill="#F4A99D" stroke="none"/>'),
    "crying": ('<path d="m37 52 14 4m26-4-14 4"/><circle cx="45" cy="64" r="4" fill="#31554B" stroke="none"/><circle cx="83" cy="64" r="4" fill="#31554B" stroke="none"/><path d="M48 90q16-16 32 0" fill="none" stroke="#31554B" stroke-width="5" stroke-linecap="round"/><path d="M39 71q-6 12-2 19 8-3 8-11m44-8q6 12 2 19-8-3-8-11" fill="#74B9CF" stroke="#42869A" stroke-width="2"/>', ''),
    "anger": ('<path d="m36 55 16 5m40-5-16 5"/><path d="M42 66q8 6 14 0m16 0q8 6 14 0"/><path d="M48 87h32" fill="none" stroke="#31554B" stroke-width="6" stroke-linecap="round"/>', '<path d="M23 49 16 38m89 11 7-11" stroke="#E97868" stroke-width="4" stroke-linecap="round"/>'),
    "surprise": ('<path d="M36 50q9-8 18 0m20 0q9-8 18 0"/><ellipse cx="45" cy="63" rx="5" ry="8" fill="#31554B"/><ellipse cx="83" cy="63" rx="5" ry="8" fill="#31554B"/><ellipse cx="64" cy="84" rx="9" ry="13" fill="#E97868"/>', ''),
    "worry": ('<path d="m37 52 13-4m28 4 13-4"/><circle cx="45" cy="63" r="4" fill="#31554B" stroke="none"/><circle cx="83" cy="63" r="4" fill="#31554B" stroke="none"/><path d="M48 86q8-8 16 0t16 0" fill="none" stroke="#31554B" stroke-width="4" stroke-linecap="round"/>', '<path d="M94 40q9 9 0 17-9-8 0-17Z" fill="#74B9CF" stroke="#42869A" stroke-width="2"/>'),
    "thinking": ('<circle cx="43" cy="61" r="4" fill="#31554B"/><circle cx="75" cy="57" r="4" fill="#31554B"/><path d="M52 85q12-7 23 0" fill="none" stroke="#31554B" stroke-width="4" stroke-linecap="round"/><path d="M13 34q3-9 11-8m-4 8 7-2" fill="none" stroke="#E9A84C" stroke-width="3" stroke-linecap="round"/>', '<path d="M89 84q15-5 19 5-10 9-18 2" fill="#B2D5C3" stroke="#31554B" stroke-width="3" stroke-linejoin="round"/>'),
    "wink": ('<circle cx="44" cy="60" r="5" fill="#31554B"/><path d="M75 60q8-8 16 0" fill="none" stroke="#31554B" stroke-width="5" stroke-linecap="round"/><path d="M47 79q18 16 36 0" fill="none" stroke="#31554B" stroke-width="5" stroke-linecap="round"/>', '<circle cx="98" cy="71" r="5" fill="#F4A99D" stroke="none"/>'),
    "relief": ('<path d="M37 61q8-10 16 0m22 0q8-10 16 0" fill="none" stroke="#31554B" stroke-width="5" stroke-linecap="round"/><path d="M48 78q16 15 32 0" fill="none" stroke="#31554B" stroke-width="5" stroke-linecap="round"/>', '<path d="M94 42q9 9 0 17-9-8 0-17Z" fill="#74B9CF" stroke="#42869A" stroke-width="2"/>'),
    "smug": ('<path d="M37 60q8-7 16 0m24 0q8-7 16 0"/><path d="M47 80q20 5 38-4" fill="none" stroke="#31554B" stroke-width="5" stroke-linecap="round"/>', '<path d="M19 63q7-5 14 0" fill="none" stroke="#31554B" stroke-width="3"/>'),
    "heart-eyes": ('<path d="M45 57c-9-10-18 4 0 16 18-12 9-26 0-16Zm38 0c-9-10-18 4 0 16 18-12 9-26 0-16Z" fill="#E86D78" stroke="#B84E63" stroke-width="2"/><path d="M47 83q17 14 34 0" fill="none" stroke="#31554B" stroke-width="5" stroke-linecap="round"/>', '<circle cx="30" cy="78" r="4" fill="#F4A99D" stroke="none"/><circle cx="98" cy="78" r="4" fill="#F4A99D" stroke="none"/>'),
}


def write_svg(path, title, viewbox, body, attrs=""):
    path.parent.mkdir(parents=True, exist_ok=True)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{viewbox.split()[2]}" height="{viewbox.split()[3]}" viewBox="{viewbox}" role="img" aria-labelledby="title">
  <title id="title">{title}</title>
  {attrs}
  {body}
</svg>\n'''
    path.write_text(svg, encoding="utf-8")


def spec(family, description, members, viewbox, palette, grammar, may_change, must_remain, stroke_widths=None):
    constraints = {"viewBox": viewbox, "palette": palette}
    if stroke_widths:
        constraints["strokeWidths"] = stroke_widths
    return {
        "schemaVersion": 1,
        "family": family,
        "description": description,
        "members": [f"{member}.svg" for member in members],
        "constraints": constraints,
        "grammar": grammar,
        "variation": {"mayChange": may_change, "mustRemain": must_remain},
    }


def generate_functional():
    folder = EXAMPLES / "functional-family"
    for name, body in FUNCTIONAL.items():
        wrapped = f'<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{body}</g>'
        write_svg(folder / f"{name}.svg", name.replace("-", " ").title(), "0 0 24 24", wrapped)
    data = spec("Field Notes · Functional", "Twelve everyday controls in one compact, rounded outline grammar.",
                FUNCTIONAL, [0, 0, 24, 24], [],
                {"unit": 2, "silhouette": "Compact single-weight outline forms with a 1.8-unit round stroke.",
                 "perspective": "flat orthographic pictograms", "detailDensity": "One clear action or object per symbol; no decoration.",
                 "lighting": "none", "opticalExceptions": ["Curves and open forms are optically centered within the 24-unit viewBox."]},
                ["main metaphor and internal geometry"], ["viewBox", "stroke token", "rounded caps and joins", "compact recognition cue"], [1.8])
    (folder / "family-spec.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def generate_game():
    folder = EXAMPLES / "game-ability-family"
    for name, body in GAME.items():
        wrapped = f'<g fill="none" stroke="#28233A" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{body}</g>'
        write_svg(folder / f"{name}.svg", name.replace("-", " ").title(), "0 0 64 64", wrapped)
    colors = ["#F27B4B", "#F5D27C", "#332541", "#BDEAF0", "#397786", "#8BC97A", "#397347", "#6FC2D1", "#F4F3DD", "#555A9B", "#A9A9E5", "#F6D276", "#78C7E4", "#6175B3", "#9BA6B7", "#DCE2E8", "#485364", "#F5C84F", "#B95E47", "#28233A"]
    data = spec("Mythic Grove · Abilities", "Eight readable spell and combat motifs, differentiated by silhouette and internal action cue.",
                GAME, [0, 0, 64, 64], colors,
                {"unit": 4, "silhouette": "Open 64-unit symbols with a central motif and a consistent dark contour.",
                 "perspective": "flat, slightly organic fantasy pictograms", "detailDensity": "Two levels: one large motif plus one action or material cue.",
                 "lighting": "flat fills, no gradients", "opticalExceptions": ["Each motif fills a similar visual area; asymmetrical forms are offset by optical balance."]},
                ["motif silhouette", "accent color", "direction of action"], ["64-unit viewBox", "dark contour family", "flat two-level construction"], [2.4, 2.5, 2.8, 3, 3.5, 4, 4.2])
    (folder / "family-spec.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def generate_emoji():
    folder = EXAMPLES / "expressive-emoji-family"
    base = '''<g stroke="#31554B" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">
  <path d="M56 26c-3-12 4-20 12-22 0 9-1 16-7 23" fill="#82B99D"/><path d="M63 27c1-12 8-18 17-18 0 9-5 16-15 21" fill="#A8D8B5"/>
  <path d="M22 51c0-19 17-33 42-33s42 14 42 33v24c0 23-19 37-42 37S22 98 22 75V51Z" fill="#D2EEDD"/>
  <path d="M31 40q12-10 24-8" fill="none" stroke="#F3F8EF" stroke-width="5"/>
</g>'''
    for name, (face, accents) in EMOJI.items():
        body = f'{base}\n<g fill="none" stroke="#31554B" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">{face}</g>\n{accents}'
        write_svg(folder / f"{name}.svg", name.replace("-", " ").title(), "0 0 128 128", body)
    palette = ["#31554B", "#82B99D", "#A8D8B5", "#D2EEDD", "#F3F8EF", "#F4A99D", "#EF9C7E", "#E97868", "#FFF6E7", "#74B9CF", "#42869A", "#E9A84C", "#E86D78", "#B84E63", "#B2D5C3"]
    data = spec("Moss · Reactions", "One sprout-topped character with twelve expressions, using gaze, brows, mouth, and restrained gesture changes.",
                EMOJI, [0, 0, 128, 128], palette,
                {"unit": 4, "silhouette": "A soft round face, two leaves, and matching head proportions across reactions.",
                 "perspective": "flat, front-facing character illustration", "detailDensity": "Face carries the emotion; small accents support but do not replace the expression.",
                 "lighting": "one quiet upper-left highlight, no gradient", "opticalExceptions": ["Feature placement moves slightly with the gaze and expression; the head silhouette remains fixed."]},
                ["brow and eye shape", "gaze direction", "mouth", "small reaction accents"],
                ["head silhouette", "leaf sprout", "outline and feature weight", "character palette"])
    (folder / "family-spec.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    generate_functional()
    generate_game()
    generate_emoji()
    total = len(FUNCTIONAL) + len(GAME) + len(EMOJI)
    print(f"Generated {total} original SVGs across 3 families (12 functional, 8 game, 12 expressive).")


if __name__ == "__main__":
    main()
