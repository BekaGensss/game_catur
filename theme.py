import pygame

# --- Window & Layout Dimensions ---
WINDOW_WIDTH = 1020
WINDOW_HEIGHT = 680

BOARD_FRAME_PAD = 16
BOARD_SIZE = 600
SQUARE_SIZE = BOARD_SIZE // 8  # 75px

BOARD_X = 40
BOARD_Y = 40
FRAME_X = BOARD_X - BOARD_FRAME_PAD
FRAME_Y = BOARD_Y - BOARD_FRAME_PAD
FRAME_SIZE = BOARD_SIZE + BOARD_FRAME_PAD * 2

PANEL_X = FRAME_X + FRAME_SIZE + 20  # 676
PANEL_Y = FRAME_Y                    # 24
PANEL_W = WINDOW_WIDTH - PANEL_X - 24  # 320
PANEL_H = FRAME_SIZE                 # 632

# --- Warm Wood & Classic Luxury Palette ---
BG_DARK = (24, 18, 15)           # Deep espresso walnut
BG_PANEL = (36, 27, 22)          # Elevated mahogany card
BG_CARD = (48, 36, 29)           # Inner card surface
BG_CARD_HOVER = (62, 47, 38)     # Hover card surface
BG_CARD_ACTIVE = (74, 56, 44)    # Active/pressed surface

BORDER_SUBTLE = (78, 59, 47)     # Warm wood border
BORDER_GOLD = (196, 154, 69)     # Brushed brass border

# Board & Frame Colors
FRAME_WOOD_OUTER = (52, 34, 23)
FRAME_WOOD_INNER = (74, 49, 33)
FRAME_BRASS_TRIM = (184, 143, 64)

BOARD_LIGHT = (236, 214, 180)    # Warm maple
BOARD_DARK = (156, 102, 68)      # Rich walnut

# Highlights & Indicators (RGBA for alpha blending)
LAST_MOVE_LIGHT = (240, 200, 90, 95)
LAST_MOVE_DARK = (225, 180, 65, 105)
SELECTED_OVERLAY = (218, 165, 32, 120)
LEGAL_DOT_COLOR = (30, 22, 18, 85)
LEGAL_RING_COLOR = (30, 22, 18, 110)
CHECK_GLOW_COLOR = (210, 48, 48, 175)

# Typography Colors
TEXT_PRIMARY = (245, 236, 222)   # Warm ivory
TEXT_SECONDARY = (189, 171, 149) # Muted sand
TEXT_MUTED = (135, 118, 100)     # Subtle taupe
TEXT_GOLD = (228, 187, 94)       # Luxury gold
TEXT_DARK = (28, 20, 15)         # For gold buttons

# Accent & Semantic Colors
GOLD_PRIMARY = (212, 168, 75)
GOLD_HOVER = (228, 185, 92)
GOLD_DARK = (158, 120, 44)

DANGER_BG = (155, 52, 48)
DANGER_HOVER = (182, 64, 58)
SUCCESS_COLOR = (96, 168, 108)
WARNING_COLOR = (224, 148, 56)
URGENT_COLOR = (218, 72, 68)


class Fonts:
    """Centralized font registry with clean system font fallbacks."""
    def __init__(self):
        preferred_sans = "DejaVu Sans, Liberation Sans, Segoe UI, Arial"
        preferred_serif = "DejaVu Serif, Liberation Serif, Georgia, Times New Roman"
        preferred_mono = "DejaVu Sans Mono, Liberation Mono, Consolas, monospace"

        self.title = pygame.font.SysFont(preferred_serif, 46, bold=True)
        self.subtitle = pygame.font.SysFont(preferred_sans, 16)
        self.h2 = pygame.font.SysFont(preferred_serif, 28, bold=True)
        self.h3 = pygame.font.SysFont(preferred_sans, 19, bold=True)
        self.body = pygame.font.SysFont(preferred_sans, 15)
        self.body_bold = pygame.font.SysFont(preferred_sans, 15, bold=True)
        self.small = pygame.font.SysFont(preferred_sans, 13)
        self.small_bold = pygame.font.SysFont(preferred_sans, 13, bold=True)
        self.coord = pygame.font.SysFont(preferred_sans, 12, bold=True)
        self.timer = pygame.font.SysFont(preferred_mono, 24, bold=True)
        self.mono = pygame.font.SysFont(preferred_mono, 14)
        self.mono_bold = pygame.font.SysFont(preferred_mono, 14, bold=True)
