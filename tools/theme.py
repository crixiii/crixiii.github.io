import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PALETTE = {
    "dark": {
        "text": "white",
        "hover": "white",
        "light": "#ffb4a2",
        "mid": "#f0654f",
        "dim": "#d9604f",
        "background": ["#2a0a0e", "#5a1620 25%", "#40101a 60%", "#1e060a"],
        "base": "30, 6, 10",
        "image_background": "rgba(0, 0, 0, 0.25)",
        "star": "255, 236, 230",
        "favicon_background": "#4a121c",
        "cursor": {"glow": "#ffb4a2", "core": "#ffe0d8", "click": "#ffffff"},
        "frb": {
            "muted": "#e8a395",
            "grid": "rgba(255, 180, 162, 0.14)",
            "accent": "#ffb4a2",
            "accent2": "#ffc86b",
            "accent3": "#6fe3c1",
            "band": "#8a2f3c",
            "plot": "#2a0c12",
            "panel": "rgba(30, 6, 10, 0.82)",
            "field": "#1e060a",
            "warn": "#ffd479",
            "err": "#ff9a9a",
            "on-mid": "#1e060a",
        },
    },
    "light": {
        "text": "#3a1218",
        "hover": "#2a0a0e",
        "light": "#c92f3f",
        "mid": "#e2552b",
        "dim": "#c9483f",
        "background": ["#fff5f2", "#ffe0d6 25%", "#fff0eb 60%", "#ffd2c4"],
        "base": "255, 245, 242",
        "image_background": "rgba(201, 47, 63, 0.08)",
        "star": "201, 47, 63",
        "cursor": {"glow": "#e2552b", "core": "#c92f3f", "click": "#7a1420"},
        "frb": {
            "muted": "#8a3a3f",
            "grid": "rgba(201, 47, 63, 0.14)",
            "accent": "#c92f3f",
            "accent2": "#b8470a",
            "accent3": "#1b7f5c",
            "band": "#ffc9bd",
            "plot": "#fffaf8",
            "panel": "rgba(255, 255, 255, 0.7)",
            "field": "#ffffff",
            "warn": "#8a5a00",
            "err": "#b3261e",
            "on-mid": "#ffffff",
        },
    },
}

RAMP_STOPS = ["#1e0408", "#5a1620", "#a32a38", "#e2552b", "#ffa38a", "#fff6f2"]
RAMP_SIZE = 15

STARFISH_TIP_RADIUS = 44
STARFISH_NOTCH_RADIUS = 11
STARFISH_FEET_RADII = (11, 20, 29, 37)

SPARKLE_RADIUS = 11
SPARKLE_WAIST = 2.4


def polar(angle, radius, sideways=0.0, center=50.0):
    theta = math.radians(angle - 90)
    x = center + radius * math.cos(theta)
    y = center + radius * math.sin(theta)
    along = math.radians(angle)
    return x + sideways * math.cos(along), y + sideways * math.sin(along)


def format_point(point):
    return f"{point[0]:.1f},{point[1]:.1f}"


def starfish_outline(tips, notches):
    path = f"M{format_point(tips[0])}"
    for arm in range(5):
        bulge = polar(72 * arm + 36, STARFISH_NOTCH_RADIUS + 1)
        following_tip = tips[(arm + 1) % 5]
        path += f" Q{format_point(bulge)} {format_point(notches[arm])}"
        path += f" Q{format_point(bulge)} {format_point(following_tip)}"
    return path + "Z"


def starfish_nodes(tips, notches):
    nodes = []
    for arm in range(5):
        angle = 72 * arm
        nodes.append((*tips[arm], 2.8))
        nodes.append((*notches[arm], 1.8))
        for step, radius in enumerate(STARFISH_FEET_RADII):
            nodes.append((*polar(angle, radius), 2.0 - 0.2 * step))
            spread = 4.2 - 0.8 * step
            for side in (-1, 1):
                nodes.append((*polar(angle, radius + 3, side * spread), 0.9))
    nodes.append((50, 50, 3.4))
    return nodes


def starfish_svg(color, animated=False, size=None):
    tips = [polar(72 * arm, STARFISH_TIP_RADIUS) for arm in range(5)]
    notches = [polar(72 * arm + 36, STARFISH_NOTCH_RADIUS) for arm in range(5)]
    outline_class = ' class="outline" pathLength="1"' if animated else ""

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"'
        ' role="img" aria-label="Starfish constellation">',
        f'<g fill="none" stroke="{color}" stroke-width="1" stroke-linejoin="round"'
        ' stroke-linecap="round" opacity=".85">',
        f'<path d="{starfish_outline(tips, notches)}"{outline_class}/>',
    ]
    for arm in range(5):
        start = polar(72 * arm, 5)
        lines.append(
            f'<line x1="{start[0]:.1f}" y1="{start[1]:.1f}"'
            f' x2="{tips[arm][0]:.1f}" y2="{tips[arm][1]:.1f}"'
            f' stroke-width=".6"{outline_class}/>'
        )
    lines.append(f'</g><g fill="{color}">')
    for index, (x, y, radius) in enumerate(starfish_nodes(tips, notches)):
        node_class = ""
        if animated:
            delay = (index * 0.37) % 2.4
            node_class = f' class="node" style="animation-delay:{delay:.2f}s"'
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}"{node_class}/>')
    lines.append("</g></svg>")
    return "\n".join(lines)


def favicon_svg(foreground, background):
    svg = starfish_svg(foreground)
    svg = svg.replace('viewBox="0 0 100 100"', 'viewBox="-6 -6 112 112" width="64" height="64"')
    backdrop = f'<rect x="-6" y="-6" width="112" height="112" rx="22" fill="{background}"/>'
    return svg.replace('<g fill="none"', backdrop + '<g fill="none"', 1)


def sparkle_path(radius, waist):
    r, w = radius, waist
    return (
        f"M0,{-r} Q{w},{-w} {r},0 Q{w},{w} 0,{r} Q{-w},{w} {-r},0 Q{-w},{-w} 0,{-r}Z"
    )


def cursor_svg(glow, core, scale=1.0):
    path = sparkle_path(SPARKLE_RADIUS, SPARKLE_WAIST)
    orbit = SPARKLE_RADIUS * 0.62
    dots = "".join(
        f'<circle cx="{x}" cy="{y}" r="1"/>'
        for x, y in ((orbit, orbit), (-orbit, orbit), (orbit, -orbit), (-orbit, -orbit))
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="-14 -14 28 28">\n'
        '<defs><filter id="glow" x="-50%" y="-50%" width="200%" height="200%">'
        '<feGaussianBlur stdDeviation="1.4"/></filter></defs>\n'
        f'<g transform="scale({scale})">\n'
        f'<path d="{path}" fill="{glow}" filter="url(#glow)"/>\n'
        f'<path d="{path}" fill="{core}" stroke="{glow}" stroke-width=".6" stroke-linejoin="round"/>\n'
        f'<g fill="{glow}">{dots}</g>\n'
        f'<circle r="1.6" fill="{glow}"/>\n'
        "</g>\n</svg>\n"
    )


def theme_css():
    blocks = []
    for mode, colors in PALETTE.items():
        selector = ":root" if mode == "dark" else ':root[data-theme="light"]'
        base = colors["base"]
        gradient = ", ".join(colors["background"])
        if mode == "dark":
            home_wash = f"linear-gradient(to bottom, rgba({base}, 0) 40%, rgba({base}, 0.8))"
            header_alpha, wash_alpha = 0.88, 0.35
        else:
            home_wash = (
                f"linear-gradient(to bottom, rgba({base}, 0.6), rgba({base}, 0.88) 75%)"
            )
            header_alpha, wash_alpha = 0.92, 0.25
        blocks.append(
            f"""{selector} {{
  color-scheme: {mode};
  --text: {colors["text"]};
  --hover: {colors["hover"]};
  --light: {colors["light"]};
  --mid: {colors["mid"]};
  --dim: {colors["dim"]};
  --page-bg: linear-gradient(to bottom, {gradient});
  --header-bg: rgba({base}, {header_alpha});
  --wash: rgba({base}, {wash_alpha});
  --home-wash: {home_wash};
  --img-bg: {colors["image_background"]};
  --shadow: rgba({base}, 0.9);
  --star-rgb: {colors["star"]};
  --loader-bg: {colors["background"][0].split()[0]};
  --loader-fg: {colors["light"]};
}}
"""
        )
    return "\n".join(blocks)


def ramp_colors():
    stops = [tuple(int(stop[i : i + 2], 16) for i in (1, 3, 5)) for stop in RAMP_STOPS]
    colors = []
    for step in range(RAMP_SIZE):
        position = step / (RAMP_SIZE - 1) * (len(stops) - 1)
        index = min(int(position), len(stops) - 2)
        fraction = position - index
        channels = (
            round(stops[index][c] + (stops[index + 1][c] - stops[index][c]) * fraction)
            for c in range(3)
        )
        colors.append("#%02x%02x%02x" % tuple(channels))
    return colors


def frb_declarations(mode):
    colors = PALETTE[mode]
    frb = colors["frb"]
    return {
        "fg": colors["text"],
        **frb,
        "light": colors["light"],
        "mid": colors["mid"],
    }


def frb_block(selector, mode, indent):
    pad = " " * indent
    declarations = "".join(
        f"{pad}  --{name}: {value};\n" for name, value in frb_declarations(mode).items()
    )
    return f"{selector} {{\n{declarations}{pad}}}"


def update_frb_page():
    path = ROOT / "frb/index.html"
    page = path.read_text()

    def replace_block(pattern, builder):
        nonlocal page
        match = re.search(pattern, page)
        indent = len(match.group(1))
        page = page[: match.start()] + match.group(1) + builder(indent) + page[match.end() :]

    replace_block(
        r"(?m)^( *)\.frb-app \{[^}]*--fg[^}]*\}",
        lambda indent: frb_block(".frb-app", "dark", indent),
    )
    replace_block(
        r'(?m)^( *):root\[data-theme="light"\] \.frb-app \{[^}]*\}',
        lambda indent: frb_block(':root[data-theme="light"] .frb-app', "light", indent),
    )

    match = re.search(r"(?m)^( *)const RAMP = \[[^\]]*\];", page)
    pad = match.group(1)
    items = "".join(f'{pad}  "{color}",\n' for color in ramp_colors())
    ramp = f"{pad}const RAMP = [\n{items}{pad}];"
    page = page[: match.start()] + ramp + page[match.end() :]
    path.write_text(page)


def update_loader_include():
    svg = starfish_svg("currentColor", animated=True)
    (ROOT / "_includes/loader.html").write_text(
        f'<div id="loader" aria-hidden="true">\n{svg}\n</div>\n'
    )


def recolor_cursors():
    for mode, suffix in (("dark", ""), ("light", "-light")):
        cursor = PALETTE[mode]["cursor"]
        (ROOT / f"assets/cursor{suffix}.svg").write_text(
            cursor_svg(cursor["glow"], cursor["core"])
        )
        (ROOT / f"assets/cursor-click{suffix}.svg").write_text(
            cursor_svg(cursor["click"], cursor["click"], scale=0.85)
        )


def main():
    dark = PALETTE["dark"]
    (ROOT / "assets/css/theme.css").write_text(theme_css())
    (ROOT / "assets/logo.svg").write_text(starfish_svg(dark["light"]) + "\n")
    (ROOT / "assets/favicon.svg").write_text(
        favicon_svg(dark["light"], dark["favicon_background"]) + "\n"
    )
    recolor_cursors()
    update_loader_include()
    update_frb_page()
    print("theme regenerated")


if __name__ == "__main__":
    main()
