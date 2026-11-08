"""
Builds animated Pencil-Sketch SVG cards for the profile README
(matching Fazal-Portfolio's #FDF0D5 paper + #1A1A1A charcoal ink + Patrick Hand font),
keeping copy clean and essential while adding subtle, real SVG/CSS animations
that work inside GitHub <img> tags.

    python scripts/build_readme_assets.py
"""

from __future__ import annotations

import base64
import math
import os
from html import escape

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(SCRIPT_DIR, "..", "assets", "readme")
FONT_PATH = os.path.join(SCRIPT_DIR, "patrick-hand.woff2")

# ─── Design Tokens (Exact match to Fazal-Portfolio AppColors) ───────────────
PAPER = "#FDF0D5"         # Warm yellowish sketchbook paper
PAPER_DEEP = "#F5E2BC"    # Subtle deeper paper tint for pills/icons
INK = "#1A1A1A"           # Primary charcoal ink
INK_SEC = "#3D3A33"       # Secondary charcoal ink
INK_MUTED = "#666055"     # Muted category label ink

FONT = "'Patrick Hand', 'Segoe Print', 'Bradley Hand', Chilanka, cursive, sans-serif"


def _font_face_css() -> str:
    if not os.path.exists(FONT_PATH):
        return ""
    with open(FONT_PATH, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return (
        "@font-face {"
        "font-family: 'Patrick Hand';"
        "font-style: normal;"
        "font-weight: 400;"
        f"src: url('data:font/woff2;base64,{b64}') format('woff2');"
        "}"
    )


FONT_CSS = _font_face_css()


# ─── Shared Animation CSS (Works inside GitHub <img> SVGs) ──────────────────
BASE_ANIM_CSS = """
  .draw {
    stroke-dasharray: var(--len, 3200);
    stroke-dashoffset: var(--len, 3200);
    animation: sketchDraw var(--dur, 1.15s) cubic-bezier(.22, 1, .36, 1) var(--delay, 0s) forwards;
  }
  .pop {
    opacity: 0.25;
    transform: translateY(5px);
    animation: sketchPop 0.50s cubic-bezier(.22, 1, .36, 1) var(--delay, 0.12s) forwards;
  }
  .float-slow {
    animation: prismFloat 4.2s ease-in-out infinite;
  }
  .float-soft {
    animation: floatSoft 3.6s ease-in-out var(--delay, 0s) infinite;
  }
  .arrow-nudge {
    animation: arrowNudge 3.0s ease-in-out var(--delay, 0s) infinite;
  }
  .hatch-breathe {
    animation: hatchBreathe 3.8s ease-in-out var(--delay, 0s) infinite;
  }
  .pencil-write {
    animation: pencilWrite 2.8s ease-in-out infinite;
  }
  .wave-drift {
    animation: waveDrift 3.0s linear infinite;
  }
  .pin-bob {
    animation: pinBob 2.8s ease-in-out infinite;
  }
  .pin-shadow {
    animation: pinShadow 2.8s ease-in-out infinite;
  }
  .snip-top {
    animation: snipTop 3.0s ease-in-out infinite;
  }
  .snip-bot {
    animation: snipBot 3.0s ease-in-out infinite;
  }
  .stitch-run {
    stroke-dasharray: 5 5;
    animation: stitchRun 1.8s linear infinite;
  }
  .ledger-write {
    stroke-dasharray: 28;
    stroke-dashoffset: 28;
    animation: ledgerWrite 3.6s ease-in-out var(--delay, 0s) infinite;
  }
  .dot-pulse {
    animation: dotPulse 3.4s ease-in-out var(--delay, 0s) infinite;
  }
  .dot-ring {
    animation: dotRing 3.4s ease-out var(--delay, 0s) infinite;
  }
  .card-back {
    animation: cardBack 3.4s ease-in-out infinite;
  }
  .card-front {
    animation: cardFront 3.4s ease-in-out infinite;
  }
  .code-pulse {
    animation: codePulse 3.4s ease-in-out infinite;
  }
  .spark-twinkle {
    animation: sparkTwinkle 3.2s ease-in-out var(--delay, 0s) infinite;
  }

  @keyframes sketchDraw {
    to { stroke-dashoffset: 0; }
  }
  @keyframes sketchPop {
    from { opacity: 0.25; transform: translateY(5px); }
    to   { opacity: 1; transform: translateY(0); }
  }
  @keyframes prismFloat {
    0%, 100% { transform: translateY(0px) rotate(0deg); }
    50%      { transform: translateY(-5px) rotate(-1.5deg); }
  }
  @keyframes floatSoft {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-2.5px); }
  }
  @keyframes arrowNudge {
    0%, 50%, 100% { transform: translate(0px, 0px); }
    68%           { transform: translate(3.2px, -3.2px); }
    82%           { transform: translate(0px, 0px); }
  }
  @keyframes hatchBreathe {
    0%, 100% { opacity: 0.68; }
    50%      { opacity: 1; }
  }
  @keyframes pencilWrite {
    0%, 100% { transform: translate(0px, 0px) rotate(18deg); }
    22%      { transform: translate(4px, -2.5px) rotate(22deg); }
    45%      { transform: translate(7px, 1.0px) rotate(15deg); }
    68%      { transform: translate(3px, -1.8px) rotate(21deg); }
    85%      { transform: translate(-1px, 0.6px) rotate(17deg); }
  }
  @keyframes waveDrift {
    from { transform: translateX(0px); }
    to   { transform: translateX(-28px); }
  }
  @keyframes pinBob {
    0%, 55%, 100% { transform: translateY(0px); }
    72%           { transform: translateY(-3.2px); }
    86%           { transform: translateY(0px); }
  }
  @keyframes pinShadow {
    0%, 55%, 100% { transform: scaleX(1); opacity: 0.45; }
    72%           { transform: scaleX(0.65); opacity: 0.22; }
    86%           { transform: scaleX(1); opacity: 0.45; }
  }
  @keyframes snipTop {
    0%, 35%, 100% { transform: rotate(0deg); }
    50%           { transform: rotate(-14deg); }
    62%           { transform: rotate(2deg); }
    74%           { transform: rotate(-10deg); }
    86%           { transform: rotate(0deg); }
  }
  @keyframes snipBot {
    0%, 35%, 100% { transform: rotate(0deg); }
    50%           { transform: rotate(14deg); }
    62%           { transform: rotate(-2deg); }
    74%           { transform: rotate(10deg); }
    86%           { transform: rotate(0deg); }
  }
  @keyframes stitchRun {
    from { stroke-dashoffset: 20; }
    to   { stroke-dashoffset: 0; }
  }
  @keyframes ledgerWrite {
    0%        { stroke-dashoffset: 28; opacity: 0.4; }
    35%, 78%  { stroke-dashoffset: 0; opacity: 1; }
    92%, 100% { stroke-dashoffset: 28; opacity: 0.4; }
  }
  @keyframes dotPulse {
    0%, 60%, 100% { transform: scale(1); opacity: 0.45; }
    30%           { transform: scale(1.4); opacity: 1; }
  }
  @keyframes dotRing {
    0%        { transform: scale(0.9); opacity: 0; }
    20%       { transform: scale(1.25); opacity: 0.60; }
    55%, 100% { transform: scale(2.4); opacity: 0; }
  }
  @keyframes cardBack {
    0%, 100% { transform: translate(0px, 0px); }
    50%      { transform: translate(-2.6px, -2.6px); }
  }
  @keyframes cardFront {
    0%, 100% { transform: translate(0px, 0px); }
    50%      { transform: translate(2.6px, 2.6px); }
  }
  @keyframes codePulse {
    0%, 100% { transform: scale(1); }
    50%      { transform: scale(1.06); }
  }
  @keyframes sparkTwinkle {
    0%, 100% { opacity: 0.25; transform: scale(0.82) rotate(0deg); }
    50%      { opacity: 0.90; transform: scale(1.16) rotate(14deg); }
  }
"""


# ─── Exact Port of SketchBorderPainter & SketchLinePainter ──────────────────
def _noise(step: int, pass_seed: int) -> float:
    return (
        math.sin(step * 2.39996 + pass_seed * 1.61803) * 0.65
        + math.cos(step * 4.12345 - pass_seed * 0.87654) * 0.35
    )


def _line_noise(step: int, pass_seed: int) -> float:
    return (
        math.sin(step * 2.51 + pass_seed * 1.37) * 0.6
        + math.cos(step * 3.93 - pass_seed * 0.91) * 0.4
    )


def wobbly_rect_path(
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    border_radius: float = 18.0,
    pass_seed: int = 1,
    amp: float = 2.0,
    inset: float = 1.0,
) -> str:
    max_r = max(0.0, min(w, h) * 0.45)
    r = max(0.0, min(border_radius, max_r))
    left = x + inset
    top = y + inset
    right = x + w - inset
    bottom = y + h - inset

    step = 1
    cmds: list[str] = []

    def add_wobbly_edge(x0: float, y0: float, x1: float, y1: float, nx: float, ny: float) -> tuple[float, float]:
        nonlocal step
        dx = x1 - x0
        dy = y1 - y0
        length = math.hypot(dx, dy)
        segments = max(3, min(14, round(length / 32.0)))
        prev_x, prev_y = x0, y0

        for i in range(1, segments + 1):
            t = i / segments
            t_mid = (i - 0.5) / segments
            edge_env = math.sin(t * math.pi)
            mid_env = math.sin(t_mid * math.pi)

            raw_end = _noise(step, pass_seed) * (0.35 if i == segments else 1.0)
            offset_end = raw_end * amp * (0.35 + 0.65 * edge_env)
            step += 1

            offset_ctrl = _noise(step, pass_seed) * amp * (0.45 + 0.75 * mid_env)
            step += 1

            tx = x0 + dx * t + nx * offset_end
            ty = y0 + dy * t + ny * offset_end
            cx = (prev_x + tx) * 0.5 + nx * offset_ctrl
            cy = (prev_y + ty) * 0.5 + ny * offset_ctrl
            cmds.append(f"Q {cx:.2f} {cy:.2f} {tx:.2f} {ty:.2f}")
            prev_x, prev_y = tx, ty
        return prev_x, prev_y

    start_x = left + r + _noise(step, pass_seed) * (amp * 0.4); step += 1
    start_y = top + _noise(step, pass_seed) * (amp * 0.5); step += 1
    cmds.append(f"M {start_x:.2f} {start_y:.2f}")

    add_wobbly_edge(start_x, start_y, right - r, top, 0.0, -1.0)
    tr_cx = right + _noise(step, pass_seed) * (amp * 0.8); step += 1
    tr_cy = top + _noise(step, pass_seed) * (amp * 0.8); step += 1
    tr_ex = right + _noise(step, pass_seed) * (amp * 0.5); step += 1
    tr_ey = top + r + _noise(step, pass_seed) * (amp * 0.4); step += 1
    cmds.append(f"Q {tr_cx:.2f} {tr_cy:.2f} {tr_ex:.2f} {tr_ey:.2f}")

    add_wobbly_edge(tr_ex, tr_ey, right, bottom - r, 1.0, 0.0)
    br_cx = right + _noise(step, pass_seed) * (amp * 0.8); step += 1
    br_cy = bottom + _noise(step, pass_seed) * (amp * 0.8); step += 1
    br_ex = right - r + _noise(step, pass_seed) * (amp * 0.4); step += 1
    br_ey = bottom + _noise(step, pass_seed) * (amp * 0.5); step += 1
    cmds.append(f"Q {br_cx:.2f} {br_cy:.2f} {br_ex:.2f} {br_ey:.2f}")

    add_wobbly_edge(br_ex, br_ey, left + r, bottom, 0.0, 1.0)
    bl_cx = left + _noise(step, pass_seed) * (amp * 0.8); step += 1
    bl_cy = bottom + _noise(step, pass_seed) * (amp * 0.8); step += 1
    bl_ex = left + _noise(step, pass_seed) * (amp * 0.5); step += 1
    bl_ey = bottom - r + _noise(step, pass_seed) * (amp * 0.4); step += 1
    cmds.append(f"Q {bl_cx:.2f} {bl_cy:.2f} {bl_ex:.2f} {bl_ey:.2f}")

    add_wobbly_edge(bl_ex, bl_ey, left, top + r, -1.0, 0.0)
    tl_cx = left + _noise(step, pass_seed) * (amp * 0.8); step += 1
    tl_cy = top + _noise(step, pass_seed) * (amp * 0.8); step += 1
    over_x = start_x + (amp * 1.8)
    over_y = start_y + _noise(step, pass_seed) * (amp * 0.5)
    cmds.append(f"Q {tl_cx:.2f} {tl_cy:.2f} {over_x:.2f} {over_y:.2f}")

    return " ".join(cmds)


def zigzag_fill_path(x: float, y: float, w: float, h: float, pass_seed: int, spacing: float = 9.5) -> str:
    slant = h * 0.55
    total_span = w + slant + spacing * 2
    total_strokes = max(4, min(95, math.ceil(total_span / spacing)))
    going_down = True
    step = 1
    cmds: list[str] = []

    for i in range(total_strokes):
        base_x = x - slant + i * spacing
        top_x = base_x + slant + _noise(step, pass_seed) * 2.2; step += 1
        top_y = y - 2.0 + _noise(step, pass_seed) * 1.8; step += 1
        bot_x = base_x + _noise(step, pass_seed) * 2.2; step += 1
        bot_y = y + h + 2.0 + _noise(step, pass_seed) * 1.8; step += 1

        sx, sy = (top_x, top_y) if going_down else (bot_x, bot_y)
        ex, ey = (bot_x, bot_y) if going_down else (top_x, top_y)
        cx = (sx + ex) * 0.5 + _noise(step, pass_seed) * 3.0; step += 1
        cy = (sy + ey) * 0.5 + _noise(step, pass_seed) * 2.2; step += 1

        if i == 0:
            cmds.append(f"M {sx:.2f} {sy:.2f}")
        else:
            tcx = sx + _noise(step, pass_seed) * 2.4; step += 1
            tcy = sy + (-2.5 if going_down else 2.5)
            cmds.append(f"Q {tcx:.2f} {tcy:.2f} {sx:.2f} {sy:.2f}")
        cmds.append(f"Q {cx:.2f} {cy:.2f} {ex:.2f} {ey:.2f}")
        going_down = not going_down

    return " ".join(cmds)


def sketch_box(
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    r: float = 18.0,
    wobble: float = 2.0,
    seed: int = 1,
    stroke_width: float = 2.2,
    fill: str | None = PAPER,
    zigzag: float = 0.0,
    extra_pass: bool = True,
    animate_draw: bool = False,
    draw_dur: float = 1.25,
    draw_delay: float = 0.0,
    breathe_hatch: bool = False,
    clip_id: str | None = None,
) -> str:
    p1 = wobbly_rect_path(x, y, w, h, border_radius=r, pass_seed=seed, amp=wobble, inset=1.0)
    p2 = wobbly_rect_path(x, y, w, h, border_radius=r, pass_seed=seed + 37, amp=wobble * 1.45, inset=2.2)
    perim = math.ceil(2.0 * (w + h) * 1.08)
    out = ""

    if clip_id:
        out += f'  <defs><clipPath id="{clip_id}"><path d="{p1}"/></clipPath></defs>\n'

    if fill:
        out += f'  <path d="{p1}" fill="{fill}"/>\n'

    if zigzag > 0.01:
        cid = f"zz_{seed}_{int(x)}_{int(y)}"
        out += f'  <defs><clipPath id="{cid}"><path d="{p1}"/></clipPath></defs>\n'
        z1 = zigzag_fill_path(x, y, w, h, seed + 17)
        z2 = zigzag_fill_path(x, y, w, h, seed + 53)
        hatch_cls = ' class="hatch-breathe"' if breathe_hatch else ""
        hatch_style = f' style="--delay:{draw_delay:.2f}s"' if breathe_hatch and draw_delay else ""
        out += f'  <g clip-path="url(#{cid})"{hatch_cls}{hatch_style}>\n'
        out += f'    <path d="{p1}" fill="{INK}" fill-opacity="{0.05 * zigzag:.3f}"/>\n'
        out += (
            f'    <path d="{z1}" fill="none" stroke="{INK}" stroke-opacity="{0.16 * zigzag:.3f}" '
            f'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>\n'
        )
        out += (
            f'    <path d="{z2}" fill="none" stroke="{INK}" stroke-opacity="{0.11 * zigzag:.3f}" '
            f'stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        )
        out += "  </g>\n"

    # Faint secondary pencil under-sketch (always visible at t=0)
    out += (
        f'  <path d="{p2}" fill="none" stroke="{INK}" stroke-opacity="0.36" '
        f'stroke-width="{stroke_width * 0.68:.2f}" stroke-linecap="round" stroke-linejoin="round"/>\n'
    )
    if extra_pass:
        p3 = wobbly_rect_path(x, y, w, h, border_radius=r, pass_seed=seed + 91, amp=wobble * 1.75, inset=0.0)
        out += (
            f'  <path d="{p3}" fill="none" stroke="{INK}" stroke-opacity="0.16" '
            f'stroke-width="{stroke_width * 0.55:.2f}" stroke-linecap="round" stroke-linejoin="round"/>\n'
        )

    draw_attr = (
        f' class="draw" style="--len:{perim};--dur:{draw_dur:.2f}s;--delay:{draw_delay:.2f}s"'
        if animate_draw
        else ""
    )
    out += (
        f'  <path d="{p1}" fill="none" stroke="{INK}" stroke-opacity="0.90" '
        f'stroke-width="{stroke_width:.2f}" stroke-linecap="round" stroke-linejoin="round"{draw_attr}/>\n'
    )
    return out


def drafting_grid(x: float, y: float, w: float, h: float, clip_id: str, spacing: int = 64) -> str:
    """Faint sketchbook architectural grid matching SpatialBackdropCanvas."""
    out = f'  <g clip-path="url(#{clip_id})" opacity="0.038">\n'
    gx = x + spacing
    idx = 1
    while gx < x + w:
        tilt = (idx % 3 - 1) * 1.2
        out += f'    <line x1="{gx}" y1="{y}" x2="{gx + tilt}" y2="{y + h}" stroke="{INK}" stroke-width="1"/>\n'
        gx += spacing
        idx += 1
    gy = y + spacing
    while gy < y + h:
        tilt = (idx % 3 - 1) * 1.2
        out += f'    <line x1="{x}" y1="{gy}" x2="{x + w}" y2="{gy + tilt}" stroke="{INK}" stroke-width="1"/>\n'
        gy += spacing
        idx += 1
    out += "  </g>\n"
    return out


def sketch_line(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    stroke_width: float = 2.0,
    wobble: float = 1.6,
    seed: int = 7,
    opacity: float = 0.85,
    animate_draw: bool = False,
    draw_dur: float = 0.85,
    draw_delay: float = 0.0,
    path_cls: str = "",
) -> str:
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    if length <= 0:
        return ""
    nx, ny = -dy / length, dx / length
    segments = max(3, min(16, round(length / 28.0)))

    def build_pass(pass_seed: int, amp: float, normal_shift: float) -> str:
        px = x0 + nx * (normal_shift + _line_noise(0, pass_seed) * amp * 0.4)
        py = y0 + ny * (normal_shift + _line_noise(0, pass_seed) * amp * 0.4)
        cmds = [f"M {px:.2f} {py:.2f}"]
        for i in range(1, segments + 1):
            t = i / segments
            off_end = _line_noise(i * 2, pass_seed) * amp
            off_ctrl = _line_noise(i * 2 + 1, pass_seed) * amp
            tx = x0 + dx * t + nx * (normal_shift + off_end)
            ty = y0 + dy * t + ny * (normal_shift + off_end)
            cx = (px + tx) * 0.5 + nx * off_ctrl
            cy = (py + ty) * 0.5 + ny * off_ctrl
            cmds.append(f"Q {cx:.2f} {cy:.2f} {tx:.2f} {ty:.2f}")
            px, py = tx, ty
        return " ".join(cmds)

    d_sec = build_pass(seed + 19, wobble * 1.3, 1.2)
    d_pri = build_pass(seed, wobble, 0.0)
    plen = math.ceil(length * 1.08)
    if path_cls:
        draw_attr = f' class="{path_cls}" style="--delay:{draw_delay:.2f}s"'
    elif animate_draw:
        draw_attr = f' class="draw" style="--len:{plen};--dur:{draw_dur:.2f}s;--delay:{draw_delay:.2f}s"'
    else:
        draw_attr = ""
    return (
        f'  <path d="{d_sec}" fill="none" stroke="{INK}" stroke-opacity="{opacity * 0.34:.2f}" '
        f'stroke-width="{stroke_width * 0.65:.2f}" stroke-linecap="round"/>\n'
        f'  <path d="{d_pri}" fill="none" stroke="{INK}" stroke-opacity="{opacity:.2f}" '
        f'stroke-width="{stroke_width:.2f}" stroke-linecap="round"{draw_attr}/>\n'
    )


def txt(
    x: float,
    y: float,
    s: str,
    *,
    size: int = 18,
    fill: str = INK,
    weight: int | str = 700,
    anchor: str = "start",
    spacing: float = 0.2,
    opacity: float = 1.0,
) -> str:
    op = f' fill-opacity="{opacity:.2f}"' if opacity < 0.999 else ""
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'  <text x="{x:.1f}" y="{y:.1f}" fill="{fill}"{op} font-size="{size}" '
        f'font-weight="{weight}" font-family="{FONT}" text-anchor="{anchor}"{sp}>'
        f"{escape(s)}</text>\n"
    )


def tag_pill_width(label: str, font_size: int = 17, h_pad: int = 18) -> int:
    return int(len(label) * font_size * 0.52 + h_pad * 2)


def sketch_tag_pills(
    x: float,
    y: float,
    labels: list[str],
    *,
    seed: int = 61,
    font_size: int = 17,
    height: int = 36,
    gap: int = 12,
    highlight_first: bool = False,
    base_delay: float = 0.18,
) -> str:
    out = ""
    cx = x
    for i, label in enumerate(labels):
        w = tag_pill_width(label, font_size=font_size)
        zz = 0.36 if (highlight_first and i == 0) else 0.0
        delay = base_delay + i * 0.08
        float_delay = i * 0.45
        out += f'  <g class="pop" style="--delay:{delay:.2f}s">\n'
        out += f'    <g class="float-soft" style="--delay:{float_delay:.2f}s">\n'
        out += sketch_box(
            cx,
            y,
            w,
            height,
            r=13,
            wobble=1.3,
            seed=seed + i * 5,
            stroke_width=1.7,
            fill=PAPER if zz > 0 else PAPER_DEEP,
            zigzag=zz,
            extra_pass=False,
            breathe_hatch=(zz > 0),
            draw_delay=float_delay,
        )
        out += txt(
            cx + w / 2,
            y + height * 0.68,
            label,
            size=font_size,
            weight=800,
            anchor="middle",
        )
        out += "    </g>\n"
        out += "  </g>\n"
        cx += w + gap
    return out


def svg_open(w: int, h: int, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">\n'
        f"  <style>{FONT_CSS}\n{BASE_ANIM_CSS}</style>\n"
    )


# ─── Hand-Drawn Animated App Icons ──────────────────────────────────────────
def _draw_app_icon(x: float, y: float, size: float, kind: str, seed: int) -> str:
    out = sketch_box(
        x, y, size, size, r=18, wobble=1.7, seed=seed,
        stroke_width=2.1, fill=PAPER_DEEP, zigzag=0.28, breathe_hatch=True,
    )
    cx, cy = x + size / 2, y + size / 2

    if kind == "copyflutter":
        out += '  <g class="card-back">\n'
        out += sketch_box(x + 13, y + 13, size - 32, size - 32, r=7, wobble=1.1, seed=seed + 2, stroke_width=1.5, fill=PAPER, extra_pass=False)
        out += "  </g>\n"
        out += '  <g class="card-front">\n'
        out += sketch_box(x + 19, y + 19, size - 32, size - 32, r=7, wobble=1.1, seed=seed + 5, stroke_width=1.8, fill=PAPER, extra_pass=False)
        out += f'    <g transform="translate({cx + 2:.1f}, {cy + 4:.1f})"><g class="code-pulse">\n'
        out += txt(0, 5, "< / >", size=16, fill=INK, weight=900, anchor="middle")
        out += "    </g></g>\n"
        out += "  </g>\n"

    elif kind == "cutcount":
        px, py = cx, cy - 1
        out += f'  <g transform="translate({px:.1f}, {py:.1f})">\n'
        out += '    <g class="snip-top">\n'
        out += f'      <circle cx="-8.5" cy="10.5" r="6" fill="{PAPER}" stroke="{INK}" stroke-width="2.0"/>\n'
        out += f'      <path d="M -4.5 5.5 L 11.5 -14.5" fill="none" stroke="{INK}" stroke-width="2.3" stroke-linecap="round"/>\n'
        out += "    </g>\n"
        out += '    <g class="snip-bot">\n'
        out += f'      <circle cx="8.5" cy="10.5" r="6" fill="{PAPER}" stroke="{INK}" stroke-width="2.0"/>\n'
        out += f'      <path d="M 4.5 5.5 L -11.5 -14.5" fill="none" stroke="{INK}" stroke-width="2.3" stroke-linecap="round"/>\n'
        out += "    </g>\n"
        out += f'    <circle cx="0" cy="0" r="2.3" fill="{INK}"/>\n'
        out += "  </g>\n"

    elif kind == "darzidairy":
        out += sketch_box(x + 15, y + 11, size - 30, size - 22, r=6, wobble=1.1, seed=seed + 4, stroke_width=1.8, fill=PAPER, extra_pass=False)
        out += (
            f'  <line class="stitch-run" x1="{x + 23}" y1="{y + 15}" x2="{x + 23}" y2="{y + size - 15}" '
            f'stroke="{INK}" stroke-width="1.7" stroke-linecap="round"/>\n'
        )
        out += sketch_line(x + 29, cy - 7, x + size - 20, cy - 7, stroke_width=1.8, wobble=0.9, seed=seed + 8, path_cls="ledger-write", draw_delay=0.0)
        out += sketch_line(x + 29, cy + 1, x + size - 24, cy + 1, stroke_width=1.8, wobble=0.9, seed=seed + 9, path_cls="ledger-write", draw_delay=0.45)
        out += sketch_line(x + 29, cy + 9, x + size - 22, cy + 9, stroke_width=1.8, wobble=0.9, seed=seed + 10, path_cls="ledger-write", draw_delay=0.9)

    return out


def _draw_arrow_button(cx: float, cy: float, seed: int, delay: float = 0.0) -> str:
    r = 21
    out = sketch_box(
        cx - r, cy - r, r * 2, r * 2, r=13, wobble=1.4, seed=seed,
        stroke_width=1.9, fill=PAPER_DEEP, zigzag=0.35, extra_pass=False,
        breathe_hatch=True, draw_delay=delay,
    )
    out += f'  <g class="arrow-nudge" style="--delay:{delay:.2f}s">\n'
    out += (
        f'    <path d="M {cx - 6} {cy + 6} L {cx + 6} {cy - 6} M {cx - 3} {cy - 6} L {cx + 6} {cy - 6} L {cx + 6} {cy + 3}" '
        f'fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
    )
    out += "  </g>\n"
    return out


# ─── Hand-Drawn Animated Pencil Nib Cursor (Ported from Fazal-Portfolio) ────
def _draw_pencil_nib(x: float, y: float) -> str:
    return f"""  <g transform="translate({x:.1f}, {y:.1f})">
    <g class="pencil-write">
      <path d="M -5 -26 L 5 -26 L 5 -8 L -5 -8 Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>
      <line x1="-1.7" y1="-26" x2="-1.7" y2="-8" stroke="{INK}" stroke-opacity="0.50" stroke-width="1.0"/>
      <line x1="1.7" y1="-26" x2="1.7" y2="-8" stroke="{INK}" stroke-opacity="0.50" stroke-width="1.0"/>
      <path d="M -5 -8 L 5 -8 L 0 5 Z" fill="{PAPER_DEEP}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>
      <path d="M -3.5 -8 Q 0 -5 3.5 -8" fill="none" stroke="{INK}" stroke-opacity="0.55" stroke-width="1.0"/>
      <path d="M -2.1 0 L 2.1 0 L 0 5 Z" fill="{INK}" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>
    </g>
  </g>\n"""


# ─── Hand-Drawn Animated Flutter Prism Sketch (Pure Charcoal on Paper) ──────
def _draw_sketch_flutter_prism(cx: float, cy: float) -> str:
    out = f'  <g transform="translate({cx:.1f}, {cy:.1f})">\n'
    out += '    <g class="float-slow">\n'
    top_wing = "M -34 10 L 14 -38 L 38 -38 L -22 22 Z"
    mid_wing = "M -14 30 L 14 2 L 38 2 L -2 42 Z"
    bot_wing = "M -2 42 L 18 22 L 38 42 L 14 42 Z"

    # Secondary faint under-sketch strokes
    out += f'      <path d="{top_wing}" transform="translate(1.5,1.2)" fill="none" stroke="{INK}" stroke-opacity="0.28" stroke-width="1.4" stroke-linejoin="round"/>\n'
    out += f'      <path d="{mid_wing}" transform="translate(1.5,1.2)" fill="none" stroke="{INK}" stroke-opacity="0.28" stroke-width="1.4" stroke-linejoin="round"/>\n'

    # Self-drawing geometric wings
    out += f'      <path d="{top_wing}" fill="{PAPER}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round" class="draw" style="--len:240;--dur:1.1s;--delay:0.1s"/>\n'
    out += f'      <path d="{mid_wing}" fill="{PAPER_DEEP}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round" class="draw" style="--len:200;--dur:1.1s;--delay:0.25s"/>\n'
    out += f'      <path d="{bot_wing}" fill="{INK}" fill-opacity="0.16" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round" class="draw" style="--len:160;--dur:1.1s;--delay:0.4s"/>\n'
    out += f'      <line x1="8" y1="38" x2="18" y2="28" stroke="{INK}" stroke-opacity="0.45" stroke-width="1.3" stroke-linecap="round"/>\n'
    out += f'      <line x1="16" y1="40" x2="24" y2="32" stroke="{INK}" stroke-opacity="0.45" stroke-width="1.3" stroke-linecap="round"/>\n'
    # Tiny twinkling hand-sketched 4-point star marks beside prism
    out += f'      <g transform="translate(-48, -14)"><path class="spark-twinkle" style="--delay:0s" d="M 0 -6 L 1.5 -1.5 L 6 0 L 1.5 1.5 L 0 6 L -1.5 1.5 L -6 0 L -1.5 -1.5 Z" fill="none" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/></g>\n'
    out += f'      <g transform="translate(50, 18)"><path class="spark-twinkle" style="--delay:1.5s" d="M 0 -5 L 1.2 -1.2 L 5 0 L 1.2 1.2 L 0 5 L -1.2 1.2 L -5 0 L -1.2 -1.2 Z" fill="none" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/></g>\n'
    out += "    </g>\n"
    out += "  </g>\n"
    return out


# ─── 1. HERO BANNER (FAZAL-E-HAQ + Flutter Developer + Pakistan) ─────────────
def render_banner() -> str:
    W, H = 1200, 240
    pad = 8
    s = svg_open(W, H, "Fazal-e-Haq — Flutter Developer")
    s += sketch_box(
        pad, pad, W - pad * 2, H - pad * 2, r=24, wobble=2.2, seed=3,
        stroke_width=2.4, fill=PAPER, animate_draw=True, draw_dur=1.35, clip_id="banner_clip",
    )
    s += drafting_grid(pad, pad, W - pad * 2, H - pad * 2, "banner_clip", spacing=64)

    # Left: Name + Double Wobbly Underline + "Flutter Developer" + Animated Pencil Nib & Wave
    lx = 56
    s += txt(lx + 3.5, 108 + 3.5, "FAZAL-E-HAQ", size=82, fill=INK, weight=900, spacing=1.8, opacity=0.20)
    s += txt(lx, 108, "FAZAL-E-HAQ", size=82, fill=INK, weight=900, spacing=1.8)

    s += sketch_line(lx, 126, lx + 320, 126, stroke_width=2.5, wobble=1.8, seed=14, animate_draw=True, draw_dur=0.9, draw_delay=0.15)
    s += sketch_line(lx, 134, lx + 200, 134, stroke_width=1.7, wobble=1.5, seed=29, opacity=0.65, animate_draw=True, draw_dur=0.8, draw_delay=0.3)

    # Role title: ONLY "Flutter Developer"
    s += txt(lx, 184, "Flutter Developer", size=38, fill=INK, weight=900, spacing=0.7)

    # Animated wavy hand-drawn underline beneath full width of "Flutter Developer" (measured w=343.7)
    wave_w = 344
    wave_y = 197
    s += f'  <defs><clipPath id="wave_clip"><rect x="{lx}" y="{wave_y - 6}" width="{wave_w}" height="12"/></clipPath></defs>\n'
    wave_pts = " ".join(
        f"{'M' if i == 0 else 'L'} {lx + i * 7} {wave_y + math.sin(i * math.pi / 2) * 2.4:.2f}"
        for i in range(60)
    )
    s += f'  <g clip-path="url(#wave_clip)"><path class="wave-drift" d="{wave_pts}" fill="none" stroke="{INK}" stroke-opacity="0.72" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></g>\n'

    # Animated hand-drawn pencil nib positioned cleanly after "Flutter Developer" (right=399.7)
    s += _draw_pencil_nib(lx + 362, 181)

    # Right: Floating Hand-Sketched Flutter Prism + Clean "Pakistan" Sketch Pill
    s += _draw_sketch_flutter_prism(1025, 90)

    px, py, pw, ph = 955, 152, 140, 38
    s += '  <g class="pop" style="--delay:0.20s">\n'
    s += sketch_box(px, py, pw, ph, r=13, wobble=1.5, seed=41, stroke_width=1.8, fill=PAPER_DEEP, zigzag=0.25, extra_pass=False, breathe_hatch=True)
    pin_x, pin_y = px + 24, py + 17
    s += f'    <g transform="translate({pin_x}, {pin_y + 10.5})"><ellipse class="pin-shadow" cx="0" cy="0" rx="3.8" ry="1.2" fill="{INK}"/></g>\n'
    s += '    <g class="pin-bob">\n'
    s += f'      <path d="M {pin_x} {pin_y + 9} C {pin_x - 6} {pin_y + 2} {pin_x - 6} {pin_y - 6} {pin_x} {pin_y - 6} C {pin_x + 6} {pin_y - 6} {pin_x + 6} {pin_y + 2} {pin_x} {pin_y + 9} Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>\n'
    s += f'      <circle cx="{pin_x}" cy="{pin_y - 1}" r="2" fill="{INK}"/>\n'
    s += '    </g>\n'
    s += txt(px + 42, py + 26, "Pakistan", size=20, fill=INK, weight=800, spacing=0.4)
    s += "  </g>\n"

    return s + "</svg>\n"


# ─── 2. FEATURED PROJECT CARD: CopyFlutter ──────────────────────────────────
def render_copyflutter_card() -> str:
    W, H = 1200, 210
    pad = 8
    seed = 19
    s = svg_open(W, H, "CopyFlutter — Open-Source Flutter UI Component & Template Library")
    s += sketch_box(
        pad, pad, W - pad * 2, H - pad * 2, r=24, wobble=2.2, seed=seed,
        stroke_width=2.4, fill=PAPER, animate_draw=True, draw_dur=1.25, draw_delay=0.1, clip_id="cf_clip",
    )
    s += drafting_grid(pad, pad, W - pad * 2, H - pad * 2, "cf_clip", spacing=64)

    ix, iy, isize = 40, 34, 74
    s += _draw_app_icon(ix, iy, isize, "copyflutter", seed + 31)

    tx = ix + isize + 24
    s += txt(tx, 68, "CopyFlutter", size=44, fill=INK, weight=900, spacing=0.5)
    s += txt(tx, 102, "Open-Source Flutter UI Component & Template Library", size=22, fill=INK_SEC, weight=700)

    # Right: "Open Live App ↗" SketchButton with gentle hatch breathe & arrow nudge
    btn_x, btn_y, btn_w, btn_h = W - 260, 46, 220, 48
    s += sketch_box(
        btn_x, btn_y, btn_w, btn_h, r=14, wobble=1.7, seed=seed + 9,
        stroke_width=2.0, fill=PAPER_DEEP, zigzag=0.42, breathe_hatch=True,
    )
    s += txt(btn_x + btn_w / 2 - 14, btn_y + 31, "Open Live App", size=20, fill=INK, weight=900, anchor="middle", spacing=0.4)
    ax, ay = btn_x + btn_w - 30, btn_y + 24
    s += '  <g class="arrow-nudge">\n'
    s += (
        f'    <path d="M {ax - 5} {ay + 5} L {ax + 5} {ay - 5} M {ax - 2} {ay - 5} L {ax + 5} {ay - 5} L {ax + 5} {ay + 2}" '
        f'fill="none" stroke="{INK}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>\n'
    )
    s += "  </g>\n"

    s += sketch_line(40, 128, W - 40, 128, stroke_width=1.8, wobble=1.6, seed=seed + 19, opacity=0.70, animate_draw=True, draw_dur=0.9, draw_delay=0.2)

    s += sketch_tag_pills(
        40,
        146,
        ["Flutter Web", "Dart", "Firebase", "GetX", "UI Components"],
        seed=seed + 61,
        font_size=17,
        height=38,
        gap=12,
        highlight_first=True,
        base_delay=0.18,
    )

    return s + "</svg>\n"


# ─── 3. SIDE-BY-SIDE PROJECT CARDS: CutCount & Darzi Dairy ──────────────────
def render_small_project_card(
    *,
    title: str,
    subtitle: str,
    tags: list[str],
    icon_kind: str,
    seed: int,
    delay: float,
) -> str:
    W, H = 590, 210
    pad = 8
    cid = f"clip_{icon_kind}"
    s = svg_open(W, H, f"{title} — {subtitle}")
    s += sketch_box(
        pad, pad, W - pad * 2, H - pad * 2, r=22, wobble=2.1, seed=seed,
        stroke_width=2.3, fill=PAPER, animate_draw=True, draw_dur=1.2, draw_delay=delay, clip_id=cid,
    )
    s += drafting_grid(pad, pad, W - pad * 2, H - pad * 2, cid, spacing=64)

    ix, iy, isize = 34, 32, 68
    s += _draw_app_icon(ix, iy, isize, icon_kind, seed + 31)

    tx = ix + isize + 20
    s += txt(tx, 64, title, size=38, fill=INK, weight=900, spacing=0.4)
    s += txt(tx, 94, subtitle, size=19, fill=INK_SEC, weight=700)

    s += _draw_arrow_button(W - 50, 56, seed + 11, delay=delay + (1.15 if icon_kind == "darzidairy" else 0.3))

    s += sketch_line(34, 124, W - 34, 124, stroke_width=1.8, wobble=1.6, seed=seed + 19, opacity=0.70, animate_draw=True, draw_dur=0.85, draw_delay=delay + 0.15)

    s += sketch_tag_pills(
        34,
        144,
        tags,
        seed=seed + 61,
        font_size=16,
        height=36,
        gap=10,
        highlight_first=True,
        base_delay=delay + 0.2,
    )

    return s + "</svg>\n"


# ─── 4. TECH STACK CARD (4 Proportional Columns) ───────────────────────────
def render_stack() -> str:
    W, H = 1200, 250
    pad = 8
    seed = 61
    s = svg_open(
        W,
        H,
        "Tech Stack — Languages & Frameworks: Flutter, Dart, Python; State Management: Provider, Riverpod, GetX; Backend & DB: Firebase, Isar DB, Supabase, REST API; Tools: Antigravity, Android Studio, Git & GitHub, VS Code, Postman",
    )
    s += sketch_box(
        pad, pad, W - pad * 2, H - pad * 2, r=24, wobble=2.2, seed=seed,
        stroke_width=2.4, fill=PAPER, animate_draw=True, draw_dur=1.3, draw_delay=0.1, clip_id="stack_clip",
    )
    s += drafting_grid(pad, pad, W - pad * 2, H - pad * 2, "stack_clip", spacing=64)

    # 4 proportional columns (sum of col widths = 1128px inside 36px left/right margins)
    groups = [
        (
            "LANGUAGES & FRAMEWORKS",
            326,
            [
                [("Flutter", True)],
                [("Dart", True)],
                [("Python", True)],
            ],
        ),
        (
            "STATE MANAGEMENT",
            262,
            [
                [("Provider", True)],
                [("Riverpod", False)],
                [("GetX", False)],
            ],
        ),
        (
            "BACKEND & DB",
            234,
            [
                [("Firebase", True)],
                [("Isar DB", False)],
                [("Supabase", False)],
                [("REST API", False)],
            ],
        ),
        (
            "TOOLS",
            306,
            [
                [("Antigravity", True)],
                [("Android Studio", False)],
                [("Git & GitHub", False)],
                [("VS Code", False), ("Postman", False)],
            ],
        ),
    ]

    x_cursor = 36.0
    pill_idx = 0
    for c, (heading, col_w, rows) in enumerate(groups):
        if c > 0:
            s += sketch_line(
                x_cursor, 28, x_cursor + (c % 2 * 2 - 1), H - 28,
                stroke_width=1.6, wobble=1.2, seed=seed + 30 + c, opacity=0.40,
                animate_draw=True, draw_dur=0.75, draw_delay=0.15 + c * 0.08,
            )

        tx = x_cursor + 24
        dot_delay = c * 0.75
        s += (
            f'  <g transform="translate({tx + 4:.1f}, 46.0)">'
            f'<circle class="dot-ring" style="--delay:{dot_delay:.2f}s" cx="0" cy="0" r="4.5" fill="none" stroke="{INK}" stroke-width="1.3"/>'
            f'<circle class="dot-pulse" style="--delay:{dot_delay:.2f}s" cx="0" cy="0" r="3.5" fill="{INK}"/>'
            f'</g>\n'
        )
        s += txt(tx + 15, 52, heading, size=15, fill=INK_MUTED, weight=900, spacing=0.9)

        for r_i, row_items in enumerate(rows):
            ny = 72 + r_i * 39
            px = tx
            for i, (name, is_core) in enumerate(row_items):
                nw = tag_pill_width(name, font_size=17, h_pad=17)
                p_delay = 0.08 + pill_idx * 0.04
                float_delay = c * 0.75 + r_i * 0.28
                s += f'  <g class="pop" style="--delay:{p_delay:.2f}s">\n'
                s += f'    <g class="float-soft" style="--delay:{float_delay:.2f}s">\n'
                s += sketch_box(
                    px,
                    ny,
                    nw,
                    32,
                    r=12,
                    wobble=1.3,
                    seed=seed + c * 19 + r_i * 7 + i * 3,
                    stroke_width=2.0 if is_core else 1.5,
                    fill=PAPER if is_core else PAPER_DEEP,
                    zigzag=0.35 if is_core else 0.0,
                    extra_pass=False,
                    breathe_hatch=is_core,
                    draw_delay=float_delay,
                )
                s += txt(px + nw / 2, ny + 22, name, size=17, fill=INK, weight=900 if is_core else 700, anchor="middle")
                s += "    </g>\n"
                s += "  </g>\n"
                px += nw + 10
                pill_idx += 1

        x_cursor += col_w

    return s + "</svg>\n"


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    for existing in os.listdir(OUT_DIR):
        if existing.endswith(".svg"):
            os.remove(os.path.join(OUT_DIR, existing))

    outputs = {
        "banner.svg": render_banner(),
        "copy-flutter.svg": render_copyflutter_card(),
        "cut-count.svg": render_small_project_card(
            title="CutCount",
            subtitle="Offline-First Barber Shop & Revenue Tracker",
            tags=["Flutter", "Dart", "Isar DB", "Provider"],
            icon_kind="cutcount",
            seed=31,
            delay=0.15,
        ),
        "darzi-dairy.svg": render_small_project_card(
            title="Darzi Dairy",
            subtitle="Offline-First Tailor Ledger & Order Book",
            tags=["Flutter", "Dart", "Isar DB", "Bilingual EN/UR"],
            icon_kind="darzidairy",
            seed=47,
            delay=0.25,
        ),
        "stack.svg": render_stack(),
    }

    for filename, content in outputs.items():
        path = os.path.join(OUT_DIR, filename)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(f"  wrote {os.path.relpath(path)}")


if __name__ == "__main__":
    main()
