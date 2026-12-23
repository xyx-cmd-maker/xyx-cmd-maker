#!/usr/bin/env python3
"""Build the light and dark profile banners.

The avatar is embedded as a data URI so the SVGs render when loaded through an
<img> tag (external references inside SVG images are blocked by browsers).
"""

from base64 import b64encode
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AVATAR = ROOT / "assets" / "avatar.png"
OUT = ROOT / "assets"

THEMES = {
    "light": {
        "bg0": "#fff8fc",
        "bg1": "#f7efff",
        "bg2": "#fceef3",
        "title": "#211528",
        "text": "#493b58",
        "muted": "#7a6a8c",
        "eyebrow": "#b12b72",
        "accent0": "#d95699",
        "accent1": "#8e69e8",
        "pill": "#ffffff",
        "frame": "#ffffff",
        "frame_stroke": "#ead8f1",
        "shadow": "#5a214b",
        "shadow_opacity": "0.24",
        "dot": "#7a2d5a",
        "dot_opacity": "0.12",
        "pink_opacity": "0.30",
        "violet_opacity": "0.22",
        "avatar_bg": "#f6f5f8",
    },
    "dark": {
        "bg0": "#0a0d18",
        "bg1": "#141021",
        "bg2": "#211021",
        "title": "#fff8fc",
        "text": "#d9cfe3",
        "muted": "#a197b6",
        "eyebrow": "#ff9dce",
        "accent0": "#ff83bd",
        "accent1": "#b198ff",
        "pill": "#1a1528",
        "frame": "#1b1728",
        "frame_stroke": "#ffffff3d",
        "shadow": "#000000",
        "shadow_opacity": "0.50",
        "dot": "#ffffff",
        "dot_opacity": "0.075",
        "pink_opacity": "0.34",
        "violet_opacity": "0.25",
        "avatar_bg": "#f6f5f8",
    },
}

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="300" viewBox="0 0 1280 300" role="img" aria-labelledby="title desc">
  <title id="title">Yuxuan Xia — GitHub profile</title>
  <desc id="desc">Deep learning, reinforcement learning, embodied intelligence, and robot motion planning and control.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{bg0}"/>
      <stop offset="0.55" stop-color="{bg1}"/>
      <stop offset="1" stop-color="{bg2}"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{accent0}"/>
      <stop offset="1" stop-color="{accent1}"/>
    </linearGradient>
    <radialGradient id="glowPink" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#ff6fae" stop-opacity="{pink_opacity}"/>
      <stop offset="1" stop-color="#ff6fae" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowViolet" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#8a66ff" stop-opacity="{violet_opacity}"/>
      <stop offset="1" stop-color="#8a66ff" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.25" fill="{dot}" fill-opacity="{dot_opacity}"/>
    </pattern>
    <clipPath id="bgClip">
      <rect width="1280" height="300" rx="28"/>
    </clipPath>
    <clipPath id="avatarClip">
      <rect x="1034" y="88" width="132" height="132" rx="28"/>
    </clipPath>
    <filter id="shadow" x="-40%" y="-40%" width="180%" height="190%">
      <feDropShadow dx="0" dy="12" stdDeviation="18" flood-color="{shadow}" flood-opacity="{shadow_opacity}"/>
    </filter>
  </defs>

  <g clip-path="url(#bgClip)">
    <rect width="1280" height="300" fill="url(#bg)"/>
    <rect width="1280" height="300" fill="url(#dots)"/>
    <circle cx="1135" cy="18" r="250" fill="url(#glowPink)"/>
    <circle cx="1235" cy="325" r="235" fill="url(#glowViolet)"/>
    <circle cx="18" cy="300" r="185" fill="url(#glowViolet)" opacity="0.7"/>
  </g>

  <g>
    <circle cx="80" cy="55" r="4.5" fill="{accent0}"/>
    <text x="96" y="61" fill="{eyebrow}" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif" font-size="14.5" font-weight="700" letter-spacing="3.1">GITHUB PROFILE / @xyx-cmd-maker</text>

    <text x="68" y="152" fill="{title}" font-family="Georgia, 'Times New Roman', serif" font-size="88" font-weight="700" letter-spacing="-1.4">Yuxuan Xia</text>
    <rect x="74" y="169" width="84" height="4" rx="2" fill="url(#accent)"/>

    <text x="72" y="212" fill="{text}" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif" font-size="20.5" font-weight="500">Deep learning · reinforcement learning · embodied intelligence</text>
    <text x="72" y="243" fill="{text}" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif" font-size="20.5" font-weight="500">robot motion planning and control · research software</text>
    <text x="72" y="278" fill="{muted}" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif" font-size="15" letter-spacing="0.25">github.com/xyx-cmd-maker  ·  ORCID 0009-0008-8822-9657</text>
  </g>

  <g>
    <rect x="947" y="104" width="12" height="12" rx="3" fill="{accent0}" opacity="0.46"/>
    <rect x="965" y="84" width="8" height="8" rx="2" fill="{accent1}" opacity="0.42"/>
    <rect x="1001" y="250" width="9" height="9" rx="2" fill="{accent1}" opacity="0.46"/>
    <rect x="985" y="267" width="6" height="6" rx="1.5" fill="{accent0}" opacity="0.52"/>
  </g>

  <g filter="url(#shadow)">
    <rect x="1010" y="64" width="180" height="180" rx="40" fill="{frame}" stroke="{frame_stroke}" stroke-width="1.5"/>
  </g>
  <rect x="1020" y="74" width="160" height="160" rx="33" fill="{avatar_bg}"/>
  <image x="1034" y="88" width="132" height="132" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatarClip)" href="data:image/png;base64,{avatar}"/>
</svg>
"""


def main() -> None:
    avatar = b64encode(AVATAR.read_bytes()).decode("ascii")
    for name, palette in THEMES.items():
        svg = TEMPLATE.format(avatar=avatar, **palette)
        out = OUT / f"banner-{name}.svg"
        out.write_text(svg, encoding="utf-8", newline="\n")
        print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
