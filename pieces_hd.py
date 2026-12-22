"""Procedural High-Definition Staunton Chess Piece Renderer.

Uses Pillow with 4x supersampling and LANCZOS downsampling to produce crisp,
anti-aliased chess pieces with soft drop shadows tailored to the Warm Wood
& Classic Luxury theme.
"""

from PIL import Image, ImageDraw, ImageFilter
import pygame

SUPERSAMPLE = 4


def _palette(is_white: bool):
    if is_white:
        return {
            "fill": (250, 242, 228, 255),
            "shade": (222, 204, 178, 255),
            "outline": (54, 36, 24, 255),
            "accent": (176, 134, 58, 255),
            "highlight": (255, 252, 246, 255),
        }
    return {
        "fill": (40, 31, 27, 255),
        "shade": (24, 18, 15, 255),
        "outline": (20, 14, 12, 255),
        "accent": (212, 168, 75, 235),
        "highlight": (92, 74, 62, 255),
    }


def _draw_base(draw: ImageDraw.ImageDraw, s: int, pal: dict, width_ratio: float = 0.68):
    w = int(s * width_ratio)
    x0 = (s - w) // 2
    x1 = x0 + w
    stroke = max(2, int(s * 0.028))

    # Bottom pedestal
    draw.rounded_rectangle(
        [x0, int(s * 0.80), x1, int(s * 0.90)],
        radius=int(s * 0.03),
        fill=pal["fill"],
        outline=pal["outline"],
        width=stroke,
    )
    # Upper collar of base
    pad = int(w * 0.08)
    draw.rounded_rectangle(
        [x0 + pad, int(s * 0.74), x1 - pad, int(s * 0.81)],
        radius=int(s * 0.02),
        fill=pal["shade"],
        outline=pal["outline"],
        width=stroke,
    )
    # Subtle accent line
    draw.line(
        [(x0 + pad + stroke, int(s * 0.835)), (x1 - pad - stroke, int(s * 0.835))],
        fill=pal["accent"],
        width=max(2, int(s * 0.015)),
    )


def _draw_pawn(draw: ImageDraw.ImageDraw, s: int, pal: dict):
    stroke = max(2, int(s * 0.028))
    cx = s // 2
    _draw_base(draw, s, pal, 0.56)

    # Stem
    draw.polygon(
        [
            (cx - int(s * 0.14), int(s * 0.74)),
            (cx + int(s * 0.14), int(s * 0.74)),
            (cx + int(s * 0.07), int(s * 0.44)),
            (cx - int(s * 0.07), int(s * 0.44)),
        ],
        fill=pal["fill"],
        outline=pal["outline"],
        width=stroke,
    )
    # Collar ring
    draw.rounded_rectangle(
        [cx - int(s * 0.13), int(s * 0.41), cx + int(s * 0.13), int(s * 0.47)],
        radius=int(s * 0.025),
        fill=pal["shade"],
        outline=pal["outline"],
        width=stroke,
    )
    # Head sphere
    r = int(s * 0.135)
    cy = int(s * 0.30)
    draw.ellipse(
        [cx - r, cy - r, cx + r, cy + r],
        fill=pal["fill"],
        outline=pal["outline"],
        width=stroke,
    )
    # Specular highlight
    hr = int(r * 0.32)
    draw.ellipse(
        [cx - r + int(s * 0.04), cy - r + int(s * 0.04), cx - r + int(s * 0.04) + hr, cy - r + int(s * 0.04) + hr],
        fill=pal["highlight"],
    )


def _draw_rook(draw: ImageDraw.ImageDraw, s: int, pal: dict):
    stroke = max(2, int(s * 0.028))
    cx = s // 2
    _draw_base(draw, s, pal, 0.66)

    # Tower body
    draw.polygon(
        [
            (cx - int(s * 0.19), int(s * 0.74)),
            (cx + int(s * 0.19), int(s * 0.74)),
            (cx + int(s * 0.15), int(s * 0.34)),
            (cx - int(s * 0.15), int(s * 0.34)),
        ],
        fill=pal["fill"],
        outline=pal["outline"],
        width=stroke,
    )
    # Turret crown base
    draw.rounded_rectangle(
        [cx - int(s * 0.21), int(s * 0.27), cx + int(s * 0.21), int(s * 0.36)],
        radius=int(s * 0.02),
        fill=pal["shade"],
        outline=pal["outline"],
        width=stroke,
    )
    # Battlements (3 merlons)
    merlon_w = int(s * 0.105)
    gap = int(s * 0.045)
    start_x = cx - int(s * 0.21)
    for i in range(3):
        mx0 = start_x + i * (merlon_w + gap)
        mx1 = mx0 + merlon_w
        draw.rectangle(
            [mx0, int(s * 0.16), mx1, int(s * 0.28)],
            fill=pal["fill"],
            outline=pal["outline"],
            width=stroke,
        )
    # Accent band
    draw.line(
        [(cx - int(s * 0.14), int(s * 0.40)), (cx + int(s * 0.14), int(s * 0.40))],
        fill=pal["accent"],
        width=max(2, int(s * 0.016)),
    )


def _draw_bishop(draw: ImageDraw.ImageDraw, s: int, pal: dict):
    stroke = max(2, int(s * 0.028))
    cx = s // 2
    _draw_base(draw, s, pal, 0.64)

    # Stem
    draw.polygon(
        [
            (cx - int(s * 0.17), int(s * 0.74)),
            (cx + int(s * 0.17), int(s * 0.74)),
            (cx + int(s * 0.10), int(s * 0.49)),
            (cx - int(s * 0.10), int(s * 0.49)),
        ],
        fill=pal["fill"],
        outline=pal["outline"],
        width=stroke,
    )
    # Collar
    draw.rounded_rectangle(
        [cx - int(s * 0.15), int(s * 0.45), cx + int(s * 0.15), int(s * 0.52)],
        radius=int(s * 0.025),
        fill=pal["shade"],
        outline=pal["outline"],
        width=stroke,
    )
    # Mitre body (teardrop/oval)
    draw.ellipse(
        [cx - int(s * 0.16), int(s * 0.19), cx + int(s * 0.16), int(s * 0.47)],
        fill=pal["fill"],
        outline=pal["outline"],
        width=stroke,
    )
    # Mitre diagonal slash
    draw.line(
        [(cx - int(s * 0.03), int(s * 0.35)), (cx + int(s * 0.09), int(s * 0.25))],
        fill=pal["accent"],
        width=max(3, int(s * 0.024)),
    )
    # Top finial knob
    fr = int(s * 0.045)
    fy = int(s * 0.15)
    draw.ellipse(
        [cx - fr, fy - fr, cx + fr, fy + fr],
        fill=pal["accent"],
        outline=pal["outline"],
        width=stroke,
    )


def _draw_knight(draw: ImageDraw.ImageDraw, s: int, pal: dict):
    stroke = max(2, int(s * 0.028))
    cx = s // 2
    _draw_base(draw, s, pal, 0.66)

    # Stylized Staunton horse silhouette
    pts = [
        (cx - int(s * 0.18), int(s * 0.74)),  # back base
        (cx + int(s * 0.18), int(s * 0.74)),  # front base
        (cx + int(s * 0.16), int(s * 0.54)),  # chest
        (cx + int(s * 0.05), int(s * 0.42)),  # throat
        (cx + int(s * 0.21), int(s * 0.38)),  # lower jaw
        (cx + int(s * 0.24), int(s * 0.31)),  # muzzle
        (cx + int(s * 0.11), int(s * 0.20)),  # forehead
        (cx + int(s * 0.05), int(s * 0.12)),  # ear tip
        (cx - int(s * 0.02), int(s * 0.18)),  # crown
        (cx - int(s * 0.16), int(s * 0.28)),  # upper mane
        (cx - int(s * 0.22), int(s * 0.46)),  # mid mane
        (cx - int(s * 0.19), int(s * 0.62)),  # lower mane
    ]
    draw.polygon(pts, fill=pal["fill"], outline=pal["outline"], width=stroke)

    # Mane accent
    draw.line(
        [
            (cx - int(s * 0.04), int(s * 0.22)),
            (cx - int(s * 0.13), int(s * 0.34)),
            (cx - int(s * 0.16), int(s * 0.52)),
        ],
        fill=pal["accent"],
        width=max(2, int(s * 0.018)),
    )
    # Eye
    er = max(3, int(s * 0.022))
    ex, ey = cx + int(s * 0.08), int(s * 0.26)
    draw.ellipse([ex - er, ey - er, ex + er, ey + er], fill=pal["accent"])


def _draw_queen(draw: ImageDraw.ImageDraw, s: int, pal: dict):
    stroke = max(2, int(s * 0.028))
    cx = s // 2
    _draw_base(draw, s, pal, 0.70)

    # Lower gown
    draw.polygon(
        [
            (cx - int(s * 0.21), int(s * 0.74)),
            (cx + int(s * 0.21), int(s * 0.74)),
            (cx + int(s * 0.14), int(s * 0.46)),
            (cx - int(s * 0.14), int(s * 0.46)),
        ],
        fill=pal["fill"],
        outline=pal["outline"],
        width=stroke,
    )
    # Crown points
    crown_pts = [
        (cx - int(s * 0.14), int(s * 0.47)),
        (cx - int(s * 0.26), int(s * 0.24)),
        (cx - int(s * 0.12), int(s * 0.35)),
        (cx - int(s * 0.09), int(s * 0.18)),
        (cx, int(s * 0.34)),
        (cx + int(s * 0.09), int(s * 0.18)),
        (cx + int(s * 0.12), int(s * 0.35)),
        (cx + int(s * 0.26), int(s * 0.24)),
        (cx + int(s * 0.14), int(s * 0.47)),
    ]
    draw.polygon(crown_pts, fill=pal["fill"], outline=pal["outline"], width=stroke)

    # Waistband
    draw.rounded_rectangle(
        [cx - int(s * 0.16), int(s * 0.44), cx + int(s * 0.16), int(s * 0.50)],
        radius=int(s * 0.02),
        fill=pal["shade"],
        outline=pal["outline"],
        width=stroke,
    )

    # Crown jewels (5 spheres)
    tips = [
        (cx - int(s * 0.26), int(s * 0.22)),
        (cx - int(s * 0.09), int(s * 0.16)),
        (cx, int(s * 0.14)),
        (cx + int(s * 0.09), int(s * 0.16)),
        (cx + int(s * 0.26), int(s * 0.22)),
    ]
    jr = int(s * 0.032)
    for tx, ty in tips:
        draw.ellipse(
            [tx - jr, ty - jr, tx + jr, ty + jr],
            fill=pal["accent"],
            outline=pal["outline"],
            width=max(2, stroke - 1),
        )


def _draw_king(draw: ImageDraw.ImageDraw, s: int, pal: dict):
    stroke = max(2, int(s * 0.028))
    cx = s // 2
    _draw_base(draw, s, pal, 0.72)

    # Royal body
    draw.polygon(
        [
            (cx - int(s * 0.22), int(s * 0.74)),
            (cx + int(s * 0.22), int(s * 0.74)),
            (cx + int(s * 0.15), int(s * 0.42)),
            (cx - int(s * 0.15), int(s * 0.42)),
        ],
        fill=pal["fill"],
        outline=pal["outline"],
        width=stroke,
    )
    # Crown dome
    draw.rounded_rectangle(
        [cx - int(s * 0.21), int(s * 0.26), cx + int(s * 0.21), int(s * 0.44)],
        radius=int(s * 0.08),
        fill=pal["fill"],
        outline=pal["outline"],
        width=stroke,
    )
    # Crown collar
    draw.rounded_rectangle(
        [cx - int(s * 0.18), int(s * 0.41), cx + int(s * 0.18), int(s * 0.48)],
        radius=int(s * 0.02),
        fill=pal["shade"],
        outline=pal["outline"],
        width=stroke,
    )
    # Cross at top
    cw = max(4, int(s * 0.05))
    draw.rectangle(
        [cx - cw // 2, int(s * 0.10), cx + cw // 2, int(s * 0.27)],
        fill=pal["accent"],
        outline=pal["outline"],
        width=max(2, stroke - 1),
    )
    draw.rectangle(
        [cx - int(s * 0.08), int(s * 0.15), cx + int(s * 0.08), int(s * 0.20)],
        fill=pal["accent"],
        outline=pal["outline"],
        width=max(2, stroke - 1),
    )
    # Vertical rib accent
    draw.line(
        [(cx, int(s * 0.49)), (cx, int(s * 0.71))],
        fill=pal["accent"],
        width=max(2, int(s * 0.016)),
    )


_DRAWERS = {
    "p": _draw_pawn,
    "r": _draw_rook,
    "n": _draw_knight,
    "b": _draw_bishop,
    "q": _draw_queen,
    "k": _draw_king,
}


def render_piece_surface(piece_char: str, target_size: int) -> pygame.Surface:
    """Render a crisp anti-aliased Staunton chess piece into a Pygame Surface."""
    is_white = piece_char.isupper()
    ptype = piece_char.lower()
    pal = _palette(is_white)

    hi_size = target_size * SUPERSAMPLE
    fg = Image.new("RGBA", (hi_size, hi_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(fg)
    _DRAWERS[ptype](draw, hi_size, pal)

    # Create soft drop shadow from foreground alpha
    alpha = fg.split()[3]
    shadow = Image.new("RGBA", (hi_size, hi_size), (12, 8, 5, 0))
    shadow_alpha = alpha.point(lambda p: int(p * 0.42))
    shadow.putalpha(shadow_alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=max(2, SUPERSAMPLE * 2)))

    combined = Image.new("RGBA", (hi_size, hi_size), (0, 0, 0, 0))
    combined.alpha_composite(shadow, (0, int(hi_size * 0.025)))
    combined.alpha_composite(fg, (0, 0))

    final_img = combined.resize((target_size, target_size), Image.Resampling.LANCZOS)
    raw = final_img.tobytes()
    return pygame.image.fromstring(raw, (target_size, target_size), "RGBA").convert_alpha()


def load_all_pieces(board_square_size: int, mini_size: int = 24):
    """Return (board_pieces, mini_pieces) dicts keyed by FEN piece char."""
    keys = ["P", "N", "B", "R", "Q", "K", "p", "n", "b", "r", "q", "k"]
    board_pieces = {k: render_piece_surface(k, board_square_size) for k in keys}
    mini_pieces = {k: render_piece_surface(k, mini_size) for k in keys}
    return board_pieces, mini_pieces
