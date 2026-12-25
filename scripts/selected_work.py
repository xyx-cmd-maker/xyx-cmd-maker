"""Refresh the typewriter in the existing, self-contained profile SVG.

From an authenticated GitHub CLI session run python3 -m scripts.selected_work.
No font files, dependencies or external resources are needed at display time.
"""

import re
from math import ceil
from pathlib import Path
from xml.etree import ElementTree

ARTWORK = Path(__file__).resolve().parents[1] / "assets" / "trajectory.svg"
START = "<!-- BEGIN selected work -->"
END = "<!-- END selected work -->"

# These stops follow the actual outlined title, including its space and period.
STOPS = (90, 177.9, 251.6, 282.3, 356, 426.2, 473.8, 547.5, 623.2, 643.7,
         741.3, 817.1, 863.6, 928.6, 971.6)
KEYS = (160, 275, 380, 480, 595, 690, 790, 890, 1060, 1210, 1320, 1420, 1530, 1690)
TYPE_MS, ERASE_MS, WRAP_MS = 66, 37, 60
TEXT_X = 148


def layout(name):
    """Fit even a 100-character slug into the left half, using at most three rows."""
    pitch = 38 if len(name) <= 84 else 31
    columns = 1080 // pitch
    lines = []
    while len(name) > columns:
        # Balance the rows, preferring a nearby separator when there is room.
        rows = ceil(len(name) / columns)
        target = ceil(len(name) / rows)
        minimum = max(columns // 3, len(name) - (rows - 1) * columns)
        choices = (n for n in range(minimum, columns + 1) if name[n - 1] in "-._")
        split = min(choices, key=lambda n: abs(target - n), default=target)
        lines.append(name[:split])
        name = name[split:]
    return lines + [name], pitch


def timed_rows(names):
    """Return each line's reveal and erase intervals, in milliseconds."""
    shows = []
    now = 2000
    for name in names:
        lines, pitch = layout(name)
        times = []
        for line in lines:
            end = now + TYPE_MS * len(line)
            times.append([now, end])
            now = end + WRAP_MS
        now += 1500 + 12 * len(name)
        for line, interval in zip(reversed(lines), reversed(times)):
            end = now + ERASE_MS * len(line)
            interval.extend([now, end])
            now = end + WRAP_MS
        shows.append((name, lines, pitch, times))
        now += 215
    return shows, now if shows else 6100


def typewriter(names):
    shows, finish = timed_rows(names)
    duration = finish + 1420
    rows = max((len(lines) for _, lines, _, _ in shows), default=0)
    baseline = (319, 253, 212, 173)[rows]
    css = [f"    #still {{--cycle:{duration}ms;--lift:{baseline - 319}px}}"]
    caret = {}

    def point(ms):
        return f"{100 * ms / duration:.6f}".rstrip("0").rstrip(".") + "%"

    def visible(key, start, end):
        css.append(f"    @keyframes {key} {{0%,100% {{opacity:0}} "
                   f"{point(start)} {{opacity:1}} {point(end)} {{opacity:0}}}}")

    def move(ms, x, y, scale=1, steps=0):
        timing = f";animation-timing-function:steps({steps},end)" if steps else ""
        caret[ms] = (f"      {point(ms)} {{transform:translate({x}px,{y}px) "
                     f"scale({scale}){timing}}}")

    move(0, STOPS[0], baseline)
    for i, start in enumerate(KEYS):
        end = finish + 65 * (len(KEYS) - i)
        visible(f"k{i}", start, end)
        move(start, STOPS[i + 1], baseline)
        move(end, STOPS[i], baseline)
    move(duration, STOPS[0], baseline)

    content = []
    if shows:
        y = baseline + 109
        visible("prompt", 1910, finish)
        move(1910, TEXT_X, y, .53)
        move(finish, STOPS[-1], baseline)
        content.append(f'  <path class="key" style="--key:prompt" transform="translate(98 {y - 21})" '
                       'd="M0 -20L21 0L0 20" stroke="url(#melt)" stroke-width="9" '
                       'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')

    for index, (name, lines, pitch, times) in enumerate(shows):
        # Static viewers see just the first name. In motion, each line has a
        # separate mask and shares its discrete timing with the moving caret.
        content.append(f'  <g data-repo="{name}" opacity="{int(index == 0)}">')
        for row, (line, interval) in enumerate(zip(lines, times)):
            a, b, c, d = interval
            key = f"row{index}_{row}"
            n = len(line)
            width = pitch * n
            y = baseline + 109 + row * 78
            scale = round(pitch / 72, 3)
            move(a, TEXT_X, y, scale, n)
            move(b, TEXT_X + width, y, scale)
            move(c, TEXT_X + width, y, scale, n)
            move(d, TEXT_X, y, scale)
            css.append(f"""    @keyframes {key} {{
      0%,100% {{transform:translateX(-{width}px)}}
      {point(a)} {{transform:translateX(-{width}px);animation-timing-function:steps({n},end)}}
      {point(b)} {{transform:translateX(0)}}
      {point(c)} {{transform:translateX(0);animation-timing-function:steps({n},end)}}
      {point(d)} {{transform:translateX(-{width}px)}}
    }}""")
            content.append(f"""    <g transform="translate({TEXT_X} {y})">
      <clipPath id="mask-{key}">
        <rect class="key" style="--key:{key}" y="-65" width="{width}" height="87"/>
      </clipPath>
      <text fill="#ffe2b3" font-size="{pitch / .6:.2f}" textLength="{width}" lengthAdjust="spacingAndGlyphs" clip-path="url(#mask-{key})">{line}</text>
    </g>""")
        content.append("  </g>")

    description = "A rover surveys a glowing trail during an eclipse."
    if names:
        description += " Featured repositories include " + ", ".join(names) + "."
    return "\n".join([
        f'  <desc id="desc">{description}</desc>', "  <style>", *css,
        "    @keyframes write {", *(caret[t] for t in sorted(caret)), "    }",
        "  </style>", '  <g id="projects">', *content, "  </g>",
    ])


def render(source, names):
    """Only the marked layer is generated. Keep the illustration byte-for-byte."""
    if any(not re.fullmatch(r"[a-zA-Z0-9._-]{1,100}", name) for name in names):
        raise ValueError("Invalid repository name")
    if source.count(START) != 1 or source.count(END) != 1 or source.index(START) >= source.index(END):
        raise ValueError("Missing or ambiguous typewriter region")
    before, _, tail = source.partition(START)
    _, _, after = tail.partition(END)
    result = before + START + "\n" + typewriter(names) + "\n  " + END + after
    ElementTree.fromstring(result)
    return result


def refresh(artwork, names):
    original = artwork.read_text(encoding="utf-8")
    updated = render(original, names)
    if updated != original:
        artwork.write_text(updated, encoding="utf-8", newline="\n")
    print(f"Verified {len(names)} public projects.")


if __name__ == "__main__":
    from scripts.selected_repos import selected_names

    refresh(ARTWORK, selected_names())
