#!/usr/bin/env python3
"""Build the light and dark animated "research focus" typewriter strips.

The SVG is fully self-contained (no third-party service or fonts) and uses
SMIL for the character-by-character reveal and cursor motion. The profile
README selects the light/dark file through <picture>.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

PHRASES = [
    "Deep learning",
    "Reinforcement learning",
    "Embodied intelligence",
    "Robot motion planning and control",
]

SLOT = 6.0            # seconds allocated to one phrase (type + hold + delete + rest)
CYCLE = SLOT * len(PHRASES)
FONT_SIZE = 32
CHAR_WIDTH = FONT_SIZE * 0.6   # monospace advance width
TEXT_X = 84
CARET_GAP = 2.0

# Per phrase: (typing time, hold time, deleting time); rest fills the slot.
TIMING = [
    (0.95, 3.45, 0.55),
    (1.35, 3.05, 0.60),
    (1.30, 3.10, 0.60),
    (1.90, 2.60, 0.80),
]

THEMES = {
    "light": {
        "bg0": "#fff8fc",
        "bg1": "#f7efff",
        "bg2": "#fceef3",
        "stroke": "#ead8f1",
        "title": "#211528",
        "muted": "#493b58",
        "eyebrow": "#b12b72",
        "accent0": "#d95699",
        "accent1": "#8e69e8",
        "node": "#d95699",
        "node_alt": "#8e69e8",
        "edge": "#8e69e8",
        "edge_opacity": "0.20",
        "dot": "#7a2d5a",
        "dot_opacity": "0.10",
        "glow_pink": "#ff6fae",
        "glow_pink_opacity": "0.22",
        "glow_violet": "#8a66ff",
        "glow_violet_opacity": "0.16",
    },
    "dark": {
        "bg0": "#0a0d18",
        "bg1": "#141021",
        "bg2": "#211021",
        "stroke": "#ffffff26",
        "title": "#fff8fc",
        "muted": "#d9cfe3",
        "eyebrow": "#ff9dce",
        "accent0": "#ff83bd",
        "accent1": "#b198ff",
        "node": "#ff83bd",
        "node_alt": "#b198ff",
        "edge": "#b198ff",
        "edge_opacity": "0.24",
        "dot": "#ffffff",
        "dot_opacity": "0.07",
        "glow_pink": "#ff6fae",
        "glow_pink_opacity": "0.20",
        "glow_violet": "#8a66ff",
        "glow_violet_opacity": "0.22",
    },
}


def num(value: float) -> str:
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text if text else "0"


def reveal_track(index: int) -> tuple[list[float], list[float]]:
    """Return (keyTimes, widths) for one phrase over the full cycle."""
    phrase = PHRASES[index]
    n = len(phrase)
    start = index * SLOT
    type_t, hold_t, delete_t = TIMING[index]
    events: list[tuple[float, float]] = [(0.0, 0.0)]

    if start > 0:
        events.append((start, 0.0))

    for k in range(1, n + 1):
        events.append((start + type_t * k / n, k * CHAR_WIDTH))

    hold_end = start + type_t + hold_t
    for j in range(1, n + 1):
        events.append((hold_end + delete_t * j / n, (n - j) * CHAR_WIDTH))

    events.append((CYCLE, 0.0))

    # Guard against duplicate/unsorted key times after rounding.
    clean: list[tuple[float, float]] = []
    for t, w in events:
        if clean and abs(t - clean[-1][0]) < 1e-9:
            clean[-1] = (t, w)
        else:
            clean.append((t, w))
    if clean[0][0] != 0.0:
        clean.insert(0, (0.0, 0.0))
    clean[-1] = (CYCLE, clean[-1][1])
    return [t / CYCLE for t, _ in clean], [w for _, w in clean]


def caret_track() -> tuple[list[float], list[float]]:
    """Return (keyTimes, x) for the single shared blinking caret."""
    events: list[tuple[float, float]] = [(0.0, TEXT_X)]
    for index, phrase in enumerate(PHRASES):
        n = len(phrase)
        start = index * SLOT
        type_t, hold_t, delete_t = TIMING[index]
        for k in range(1, n + 1):
            events.append((start + type_t * k / n, TEXT_X + k * CHAR_WIDTH + CARET_GAP))
        hold_end = start + type_t + hold_t
        for j in range(1, n + 1):
            remaining = n - j
            events.append(
                (
                    hold_end + delete_t * j / n,
                    TEXT_X + remaining * CHAR_WIDTH + (CARET_GAP if remaining else 0.0),
                )
            )
    events.append((CYCLE, TEXT_X))

    clean: list[tuple[float, float]] = []
    for t, x in events:
        if clean and abs(t - clean[-1][0]) < 1e-9:
            clean[-1] = (t, x)
        else:
            clean.append((t, x))
    if clean[0][0] != 0.0:
        clean.insert(0, (0.0, TEXT_X))
    clean[-1] = (CYCLE, TEXT_X)
    return [t / CYCLE for t, _ in clean], [x for _, x in clean]


def track_attrs(times: list[float], values: list[float]) -> str:
    assert len(times) == len(values)
    assert all(b > a for a, b in zip(times, times[1:])), "keyTimes must be strictly increasing"
    key_times = ";".join(num(t) for t in times)
    vals = ";".join(num(v) for v in values)
    return f'keyTimes="{key_times}" values="{vals}" calcMode="discrete" dur="{num(CYCLE)}s" repeatCount="indefinite"'


def build_svg(theme: dict[str, str]) -> str:
    clip_paths = []
    phrase_groups = []
    for index, phrase in enumerate(PHRASES):
        times, widths = reveal_track(index)
        clip_paths.append(
            f'    <clipPath id="reveal-clip-{index}">\n'
            f'      <rect x="{TEXT_X}" y="40" width="0" height="56">\n'
            f'        <animate attributeName="width" {track_attrs(times, widths)}/>\n'
            f'      </rect>\n'
            f'    </clipPath>'
        )
        text_width = len(phrase) * CHAR_WIDTH
        phrase_groups.append(
            f'    <g clip-path="url(#reveal-clip-{index})">\n'
            f'      <text x="{TEXT_X}" y="82" fill="url(#ink)" font-family="ui-monospace, SFMono-Regular, \'SF Mono\', Menlo, Consolas, \'Liberation Mono\', monospace" '
            f'font-size="{FONT_SIZE}" font-weight="600" letter-spacing="0" textLength="{num(text_width)}" lengthAdjust="spacing">{phrase}</text>\n'
            f'    </g>'
        )

    caret_times, caret_x = caret_track()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="108" viewBox="0 0 1280 108" role="img" aria-labelledby="title desc">
  <title id="title">Research focus — animated typewriter</title>
  <desc id="desc">A typewriter cycles through: deep learning; reinforcement learning; embodied intelligence; robot motion planning and control.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{theme["bg0"]}"/>
      <stop offset="0.55" stop-color="{theme["bg1"]}"/>
      <stop offset="1" stop-color="{theme["bg2"]}"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{theme["accent0"]}"/>
      <stop offset="1" stop-color="{theme["accent1"]}"/>
    </linearGradient>
    <linearGradient id="ink" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{theme["accent0"]}"/>
      <stop offset="0.55" stop-color="{theme["accent1"]}"/>
      <stop offset="1" stop-color="{theme["accent0"]}"/>
    </linearGradient>
    <radialGradient id="glowPink" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{theme["glow_pink"]}" stop-opacity="{theme["glow_pink_opacity"]}"/>
      <stop offset="1" stop-color="{theme["glow_pink"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowViolet" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{theme["glow_violet"]}" stop-opacity="{theme["glow_violet_opacity"]}"/>
      <stop offset="1" stop-color="{theme["glow_violet"]}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.15" fill="{theme["dot"]}" fill-opacity="{theme["dot_opacity"]}"/>
    </pattern>
    <clipPath id="bgClip">
      <rect width="1280" height="108" rx="24"/>
    </clipPath>
{chr(10).join(clip_paths)}
    <style>
      .caret {{ animation: caret-blink 1.05s steps(1, end) infinite; }}
      @keyframes caret-blink {{ 0%, 49.9% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      .breathe {{ animation: breathe 3.2s ease-in-out infinite; }}
      @keyframes breathe {{ 0%, 100% {{ opacity: 0.55; }} 50% {{ opacity: 1; }} }}
      .flow {{ animation: flow 2.8s linear infinite; }}
      @keyframes flow {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: -36; }} }}
      .node {{ animation: node 3.2s ease-in-out infinite; }}
      @keyframes node {{ 0%, 100% {{ opacity: 0.55; }} 50% {{ opacity: 1; }} }}
    </style>
  </defs>

  <g clip-path="url(#bgClip)">
    <rect width="1280" height="108" fill="url(#bg)"/>
    <rect width="1280" height="108" fill="url(#dots)"/>
    <circle cx="1080" cy="0" r="180" fill="url(#glowPink)"/>
    <circle cx="1270" cy="128" r="170" fill="url(#glowViolet)"/>
  </g>
  <rect x="0.75" y="0.75" width="1278.5" height="106.5" rx="23.25" fill="none" stroke="{theme["stroke"]}" stroke-width="1.5"/>

  <g>
    <circle class="breathe" cx="51" cy="30" r="4" fill="url(#accent)"/>
    <text x="66" y="34.5" fill="{theme["eyebrow"]}" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif" font-size="12.5" font-weight="700" letter-spacing="2.8">RESEARCH FOCUS</text>

    <path d="M48 58 L57 67 L48 76" fill="none" stroke="url(#accent)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
{chr(10).join(phrase_groups)}

    <rect class="caret" x="{TEXT_X}" y="49" width="3.6" height="40" rx="1.8" fill="url(#accent)">
      <animate attributeName="x" {track_attrs(caret_times, caret_x)}/>
    </rect>
  </g>

  <!-- Animated neural-graph motif -->
  <g>
    <g fill="none" stroke="{theme["edge"]}" stroke-opacity="{theme["edge_opacity"]}" stroke-width="1.4">
      <path d="M1004 32 Q1041 30 1080 42"/>
      <path d="M1004 32 Q1041 50 1080 70"/>
      <path d="M1004 56 Q1041 44 1080 42"/>
      <path d="M1004 56 Q1041 58 1080 70"/>
      <path d="M1004 80 Q1041 60 1080 42"/>
      <path d="M1004 80 Q1041 72 1080 70"/>
      <path d="M1080 42 Q1118 44 1158 55"/>
      <path d="M1080 70 Q1118 68 1158 57"/>
    </g>
    <g fill="none" stroke="url(#accent)" stroke-opacity="0.72" stroke-width="1.7" stroke-linecap="round" stroke-dasharray="3 9">
      <path class="flow" d="M1004 32 Q1041 30 1080 42"/>
      <path class="flow" style="animation-delay:-0.7s" d="M1004 56 Q1041 58 1080 70"/>
      <path class="flow" style="animation-delay:-1.4s" d="M1004 80 Q1041 60 1080 42"/>
      <path class="flow" style="animation-delay:-2.1s" d="M1080 42 Q1118 44 1158 55"/>
      <path class="flow" style="animation-delay:-1.0s" d="M1080 70 Q1118 68 1158 57"/>
    </g>
    <g fill="{theme["node"]}">
      <circle class="node" cx="1004" cy="32" r="4"/>
      <circle class="node" style="animation-delay:-1.0s" cx="1004" cy="56" r="4"/>
      <circle class="node" style="animation-delay:-2.0s" cx="1004" cy="80" r="4"/>
    </g>
    <g fill="{theme["node_alt"]}">
      <circle class="node" style="animation-delay:-0.5s" cx="1080" cy="42" r="4.4"/>
      <circle class="node" style="animation-delay:-1.5s" cx="1080" cy="70" r="4.4"/>
    </g>
    <circle cx="1158" cy="56" r="5.6" fill="url(#accent)"/>
    <circle cx="1158" cy="56" r="10" fill="none" stroke="{theme["accent1"]}" stroke-width="1.4" opacity="0">
      <animate attributeName="r" values="10;23" dur="3.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.45;0" dur="3.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="1158" cy="56" r="10" fill="none" stroke="{theme["accent0"]}" stroke-width="1.4" opacity="0">
      <animate attributeName="r" values="10;23" dur="3.2s" begin="1.6s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.45;0" dur="3.2s" begin="1.6s" repeatCount="indefinite"/>
    </circle>
  </g>
</svg>
'''


def main() -> None:
    for name, theme in THEMES.items():
        svg = build_svg(theme)
        out = OUT / f"focus-{name}.svg"
        out.write_text(svg, encoding="utf-8", newline="\n")
        print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
