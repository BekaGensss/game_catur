"""Modern Warm Wood & Classic Luxury UI components for Pygame."""

import pygame
import theme as T
from chess_engine import DIFFICULTY_EASY, DIFFICULTY_MEDIUM, DIFFICULTY_HARD, compute_material_advantage


def board_to_screen(row: int, col: int, flipped: bool):
    sr = 7 - row if flipped else row
    sc = 7 - col if flipped else col
    return T.BOARD_X + sc * T.SQUARE_SIZE, T.BOARD_Y + sr * T.SQUARE_SIZE


def screen_to_board(mx: int, my: int, flipped: bool):
    if not (T.BOARD_X <= mx < T.BOARD_X + T.BOARD_SIZE and T.BOARD_Y <= my < T.BOARD_Y + T.BOARD_SIZE):
        return None
    sc = (mx - T.BOARD_X) // T.SQUARE_SIZE
    sr = (my - T.BOARD_Y) // T.SQUARE_SIZE
    row = 7 - sr if flipped else sr
    col = 7 - sc if flipped else sc
    return (row, col)


def _draw_alpha_rect(surface, color_rgba, rect, radius=0):
    s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    if radius > 0:
        pygame.draw.rect(s, color_rgba, (0, 0, rect[2], rect[3]), border_radius=radius)
    else:
        s.fill(color_rgba)
    surface.blit(s, (rect[0], rect[1]))


def draw_button(
    win,
    rect: pygame.Rect,
    label: str,
    font: pygame.font.Font,
    mouse_pos,
    variant: str = "secondary",
    active: bool = False,
    disabled: bool = False,
    radius: int = 10,
):
    hovered = rect.collidepoint(mouse_pos) and not disabled

    if disabled:
        bg = (40, 31, 26)
        border = (60, 47, 39)
        fg = T.TEXT_MUTED
    elif variant == "primary":
        bg = T.GOLD_HOVER if hovered else T.GOLD_PRIMARY
        border = T.GOLD_HOVER
        fg = T.TEXT_DARK
    elif variant == "danger":
        bg = T.DANGER_HOVER if hovered else T.DANGER_BG
        border = (205, 84, 78) if hovered else (175, 66, 62)
        fg = T.TEXT_PRIMARY
    elif variant == "segment":
        if active:
            bg = T.GOLD_PRIMARY
            border = T.GOLD_HOVER
            fg = T.TEXT_DARK
        else:
            bg = T.BG_CARD_HOVER if hovered else T.BG_CARD
            border = T.BORDER_GOLD if hovered else T.BORDER_SUBTLE
            fg = T.TEXT_PRIMARY if hovered else T.TEXT_SECONDARY
    else:  # secondary
        bg = T.BG_CARD_HOVER if hovered else T.BG_CARD
        border = T.BORDER_GOLD if (hovered or active) else T.BORDER_SUBTLE
        fg = T.TEXT_GOLD if active else T.TEXT_PRIMARY

    pygame.draw.rect(win, bg, rect, border_radius=radius)
    pygame.draw.rect(win, border, rect, width=1, border_radius=radius)

    txt = font.render(label, True, fg)
    win.blit(txt, txt.get_rect(center=rect.center))
    return rect


def draw_board_and_frame(
    win,
    fonts: T.Fonts,
    flipped: bool,
    last_move,
    selected_piece,
    legal_moves,
    board,
    king_in_check_pos,
):
    # Outer drop shadow
    shadow_rect = pygame.Rect(T.FRAME_X + 4, T.FRAME_Y + 6, T.FRAME_SIZE, T.FRAME_SIZE)
    _draw_alpha_rect(win, (0, 0, 0, 110), shadow_rect, radius=14)

    # Wooden frame
    frame_rect = pygame.Rect(T.FRAME_X, T.FRAME_Y, T.FRAME_SIZE, T.FRAME_SIZE)
    pygame.draw.rect(win, T.FRAME_WOOD_OUTER, frame_rect, border_radius=12)
    pygame.draw.rect(win, T.FRAME_WOOD_INNER, frame_rect, width=2, border_radius=12)

    # Inner brass trim around the 8x8 board
    trim_rect = pygame.Rect(T.BOARD_X - 2, T.BOARD_Y - 2, T.BOARD_SIZE + 4, T.BOARD_SIZE + 4)
    pygame.draw.rect(win, T.FRAME_BRASS_TRIM, trim_rect, width=2, border_radius=3)

    # Squares
    for row in range(8):
        for col in range(8):
            sx, sy = board_to_screen(row, col, flipped)
            is_light = (row + col) % 2 == 0
            sq_color = T.BOARD_LIGHT if is_light else T.BOARD_DARK
            pygame.draw.rect(win, sq_color, (sx, sy, T.SQUARE_SIZE, T.SQUARE_SIZE))

            # Last move highlight
            if last_move and ((row, col) == last_move[0] or (row, col) == last_move[1]):
                lm_col = T.LAST_MOVE_LIGHT if is_light else T.LAST_MOVE_DARK
                _draw_alpha_rect(win, lm_col, (sx, sy, T.SQUARE_SIZE, T.SQUARE_SIZE))

            # Selected square highlight
            if selected_piece == (row, col):
                _draw_alpha_rect(win, T.SELECTED_OVERLAY, (sx, sy, T.SQUARE_SIZE, T.SQUARE_SIZE))
                pygame.draw.rect(win, T.GOLD_PRIMARY, (sx, sy, T.SQUARE_SIZE, T.SQUARE_SIZE), width=3)

            # King in check glow
            if king_in_check_pos == (row, col):
                glow = pygame.Surface((T.SQUARE_SIZE, T.SQUARE_SIZE), pygame.SRCALPHA)
                center = (T.SQUARE_SIZE // 2, T.SQUARE_SIZE // 2)
                for r_rad, alpha in [(36, 55), (28, 95), (20, 145)]:
                    pygame.draw.circle(glow, (215, 42, 42, alpha), center, r_rad)
                win.blit(glow, (sx, sy))

    # Coordinates (inside edge squares for clean modern look)
    for idx in range(8):
        # Rank numbers on left column
        board_row = (7 - idx) if flipped else idx
        rank_label = str(8 - board_row)
        is_light_left = (board_row + (7 if flipped else 0)) % 2 == 0
        coord_col = T.BOARD_DARK if is_light_left else T.BOARD_LIGHT
        txt = fonts.coord.render(rank_label, True, coord_col)
        win.blit(txt, (T.BOARD_X + 4, T.BOARD_Y + idx * T.SQUARE_SIZE + 3))

        # File letters on bottom row
        board_col = (7 - idx) if flipped else idx
        file_label = chr(ord('a') + board_col)
        is_light_bot = ((0 if flipped else 7) + board_col) % 2 == 0
        coord_col = T.BOARD_DARK if is_light_bot else T.BOARD_LIGHT
        txt = fonts.coord.render(file_label, True, coord_col)
        win.blit(
            txt,
            (
                T.BOARD_X + (idx + 1) * T.SQUARE_SIZE - txt.get_width() - 4,
                T.BOARD_Y + T.BOARD_SIZE - txt.get_height() - 3,
            ),
        )

    # Legal move indicators
    if legal_moves:
        dot_surf = pygame.Surface((T.SQUARE_SIZE, T.SQUARE_SIZE), pygame.SRCALPHA)
        center = (T.SQUARE_SIZE // 2, T.SQUARE_SIZE // 2)
        for nr, nc in legal_moves:
            sx, sy = board_to_screen(nr, nc, flipped)
            dot_surf.fill((0, 0, 0, 0))
            if board[nr][nc] == " ":
                pygame.draw.circle(dot_surf, T.LEGAL_DOT_COLOR, center, 10)
            else:
                pygame.draw.circle(dot_surf, T.LEGAL_RING_COLOR, center, T.SQUARE_SIZE // 2 - 4, width=5)
            win.blit(dot_surf, (sx, sy))


def _format_time(seconds):
    if seconds is None:
        return "∞"
    s = max(0, int(seconds))
    return f"{s // 60:02d}:{s % 60:02d}"


def _draw_player_card(
    win,
    fonts: T.Fonts,
    rect: pygame.Rect,
    name: str,
    subtitle: str,
    is_white_side: bool,
    is_active: bool,
    time_left,
    captured_pieces: list,
    advantage: int,
    mini_pieces: dict,
):
    bg = T.BG_CARD_ACTIVE if is_active else T.BG_CARD
    border = T.BORDER_GOLD if is_active else T.BORDER_SUBTLE
    pygame.draw.rect(win, bg, rect, border_radius=12)
    pygame.draw.rect(win, border, rect, width=2 if is_active else 1, border_radius=12)

    # Avatar badge
    badge_x = rect.x + 14
    badge_y = rect.y + 14
    badge_r = 16
    badge_fill = (246, 236, 218) if is_white_side else (34, 25, 20)
    badge_border = T.GOLD_PRIMARY if is_active else T.BORDER_SUBTLE
    pygame.draw.circle(win, badge_fill, (badge_x + badge_r, badge_y + badge_r), badge_r)
    pygame.draw.circle(win, badge_border, (badge_x + badge_r, badge_y + badge_r), badge_r, width=2)

    # Active indicator dot
    if is_active:
        pygame.draw.circle(win, T.SUCCESS_COLOR, (badge_x + badge_r * 2 - 2, badge_y + 4), 5)

    # Name & subtitle
    name_surf = fonts.body_bold.render(name, True, T.TEXT_PRIMARY)
    sub_surf = fonts.small.render(subtitle, True, T.TEXT_GOLD if is_active else T.TEXT_MUTED)
    win.blit(name_surf, (badge_x + badge_r * 2 + 10, rect.y + 11))
    win.blit(sub_surf, (badge_x + badge_r * 2 + 10, rect.y + 30))

    # Clock pill on top right
    time_str = _format_time(time_left)
    if time_left is not None and time_left <= 30 and is_active:
        timer_color = T.URGENT_COLOR
    elif is_active:
        timer_color = T.TEXT_GOLD
    else:
        timer_color = T.TEXT_SECONDARY

    clock_rect = pygame.Rect(rect.right - 92, rect.y + 12, 80, 36)
    clock_bg = (26, 19, 15) if is_active else (34, 25, 20)
    pygame.draw.rect(win, clock_bg, clock_rect, border_radius=8)
    pygame.draw.rect(win, T.BORDER_GOLD if is_active else T.BORDER_SUBTLE, clock_rect, width=1, border_radius=8)
    t_surf = fonts.timer.render(time_str, True, timer_color)
    win.blit(t_surf, t_surf.get_rect(center=clock_rect.center))

    # Captured pieces row
    cap_y = rect.y + 56
    cap_x = rect.x + 14
    order = {'q': 0, 'r': 1, 'b': 2, 'n': 3, 'p': 4}
    sorted_caps = sorted(captured_pieces, key=lambda p: order.get(p.lower(), 5))
    max_icons = 11
    for i, p in enumerate(sorted_caps[:max_icons]):
        win.blit(mini_pieces[p], (cap_x + i * 20, cap_y))
    if len(sorted_caps) > max_icons:
        more = fonts.small.render(f"+{len(sorted_caps) - max_icons}", True, T.TEXT_MUTED)
        win.blit(more, (cap_x + max_icons * 20 + 2, cap_y + 4))

    if advantage > 0:
        adv_surf = fonts.small_bold.render(f"+{advantage}", True, T.TEXT_GOLD)
        adv_x = min(rect.right - adv_surf.get_width() - 14, cap_x + len(sorted_caps[:max_icons]) * 20 + 8)
        win.blit(adv_surf, (adv_x, cap_y + 4))


def draw_side_panel(
    win,
    fonts: T.Fonts,
    mouse_pos,
    turn: str,
    game_mode: str,
    ai_depth: int,
    ai_is_thinking: bool,
    white_time,
    black_time,
    white_captured: list,
    black_captured: list,
    move_log: list,
    move_scroll: int,
    board,
    mini_pieces: dict,
    flipped: bool,
    is_muted: bool,
    in_check: bool,
):
    panel_rect = pygame.Rect(T.PANEL_X, T.PANEL_Y, T.PANEL_W, T.PANEL_H)
    pygame.draw.rect(win, T.BG_PANEL, panel_rect, border_radius=14)
    pygame.draw.rect(win, T.BORDER_SUBTLE, panel_rect, width=1, border_radius=14)

    white_adv, black_adv = compute_material_advantage(board)
    diff_labels = {DIFFICULTY_EASY: "Mudah", DIFFICULTY_MEDIUM: "Sedang", DIFFICULTY_HARD: "Sulit"}

    if game_mode == "VS_AI":
        black_name = f"AI · {diff_labels.get(ai_depth, 'AI')}"
        white_name = "Anda (Putih)"
    else:
        black_name = "Pemain Hitam"
        white_name = "Pemain Putih"

    black_sub = "AI sedang berpikir..." if ai_is_thinking else ("Giliran Jalan" if turn == 'black' else "Menunggu")
    white_sub = "Giliran Jalan" if turn == 'white' else "Menunggu"

    top_is_white = flipped
    top_rect = pygame.Rect(T.PANEL_X + 12, T.PANEL_Y + 12, T.PANEL_W - 24, 90)
    bot_rect = pygame.Rect(T.PANEL_X + 12, T.PANEL_Y + T.PANEL_H - 196, T.PANEL_W - 24, 90)

    if top_is_white:
        _draw_player_card(win, fonts, top_rect, white_name, white_sub, True, turn == 'white', white_time, black_captured, white_adv, mini_pieces)
        _draw_player_card(win, fonts, bot_rect, black_name, black_sub, False, turn == 'black', black_time, white_captured, black_adv, mini_pieces)
    else:
        _draw_player_card(win, fonts, top_rect, black_name, black_sub, False, turn == 'black', black_time, white_captured, black_adv, mini_pieces)
        _draw_player_card(win, fonts, bot_rect, white_name, white_sub, True, turn == 'white', white_time, black_captured, white_adv, mini_pieces)

    # Status / Check banner or Move History
    log_top = top_rect.bottom + 10
    log_bottom = bot_rect.top - 10
    log_rect = pygame.Rect(T.PANEL_X + 12, log_top, T.PANEL_W - 24, log_bottom - log_top)
    pygame.draw.rect(win, T.BG_CARD, log_rect, border_radius=12)
    pygame.draw.rect(win, T.BORDER_SUBTLE, log_rect, width=1, border_radius=12)

    # Header inside log
    hdr_y = log_rect.y + 10
    hdr_surf = fonts.small_bold.render("RIWAYAT LANGKAH", True, T.TEXT_SECONDARY)
    win.blit(hdr_surf, (log_rect.x + 14, hdr_y))

    if in_check:
        chk_surf = fonts.small_bold.render("SEKAK!", True, T.URGENT_COLOR)
        win.blit(chk_surf, (log_rect.right - chk_surf.get_width() - 14, hdr_y))
    elif ai_is_thinking:
        ai_surf = fonts.small_bold.render("AI Berpikir...", True, T.TEXT_GOLD)
        win.blit(ai_surf, (log_rect.right - ai_surf.get_width() - 14, hdr_y))

    pygame.draw.line(win, T.BORDER_SUBTLE, (log_rect.x + 12, hdr_y + 22), (log_rect.right - 12, hdr_y + 22))

    # Move pairs
    list_area = pygame.Rect(log_rect.x + 8, hdr_y + 28, log_rect.width - 16, log_rect.height - 44)
    pairs = []
    for i in range(0, len(move_log), 2):
        w_mv = move_log[i]
        b_mv = move_log[i + 1] if i + 1 < len(move_log) else ""
        pairs.append((i // 2 + 1, w_mv, b_mv))

    row_h = 24
    visible_rows = max(1, list_area.height // row_h)
    max_scroll = max(0, len(pairs) - visible_rows)
    clamped_scroll = max(0, min(move_scroll, max_scroll))

    if not pairs:
        empty_surf = fonts.small.render("Belum ada langkah.", True, T.TEXT_MUTED)
        win.blit(empty_surf, empty_surf.get_rect(center=list_area.center))
    else:
        win.set_clip(list_area)
        for idx in range(clamped_scroll, min(len(pairs), clamped_scroll + visible_rows)):
            num, w_mv, b_mv = pairs[idx]
            ry = list_area.y + (idx - clamped_scroll) * row_h
            if idx % 2 == 0:
                pygame.draw.rect(win, (42, 31, 25), (list_area.x, ry, list_area.width, row_h), border_radius=5)

            num_s = fonts.mono.render(f"{num}.", True, T.TEXT_MUTED)
            is_last_w = (idx * 2 == len(move_log) - 1)
            is_last_b = (idx * 2 + 1 == len(move_log) - 1)
            w_s = fonts.mono_bold.render(w_mv, True, T.TEXT_GOLD if is_last_w else T.TEXT_PRIMARY)
            b_s = fonts.mono_bold.render(b_mv, True, T.TEXT_GOLD if is_last_b else T.TEXT_PRIMARY)

            win.blit(num_s, (list_area.x + 8, ry + 4))
            win.blit(w_s, (list_area.x + 48, ry + 4))
            win.blit(b_s, (list_area.x + 152, ry + 4))
        win.set_clip(None)

    # Action Buttons (2 rows of 3)
    btn_y1 = T.PANEL_Y + T.PANEL_H - 96
    btn_y2 = T.PANEL_Y + T.PANEL_H - 50
    bw = (T.PANEL_W - 24 - 16) // 3
    bh = 38
    gap = 8
    bx0 = T.PANEL_X + 12

    buttons = {}
    buttons['undo'] = draw_button(win, pygame.Rect(bx0, btn_y1, bw, bh), "Undo", fonts.small_bold, mouse_pos, disabled=ai_is_thinking)
    buttons['flip'] = draw_button(win, pygame.Rect(bx0 + bw + gap, btn_y1, bw, bh), "Putar", fonts.small_bold, mouse_pos, active=flipped)
    buttons['mute'] = draw_button(win, pygame.Rect(bx0 + (bw + gap) * 2, btn_y1, bw, bh), "Bisu" if is_muted else "Suara", fonts.small_bold, mouse_pos, active=not is_muted)

    buttons['save'] = draw_button(win, pygame.Rect(bx0, btn_y2, bw, bh), "Simpan", fonts.small_bold, mouse_pos, disabled=ai_is_thinking)
    buttons['resign'] = draw_button(win, pygame.Rect(bx0 + bw + gap, btn_y2, bw, bh), "Menyerah", fonts.small_bold, mouse_pos, variant="danger", disabled=ai_is_thinking)
    buttons['menu'] = draw_button(win, pygame.Rect(bx0 + (bw + gap) * 2, btn_y2, bw, bh), "Menu", fonts.small_bold, mouse_pos)

    return buttons, max_scroll, log_rect


def draw_main_menu(win, fonts: T.Fonts, mouse_pos, ai_depth: int, time_minutes: int, has_save: bool, king_icon: pygame.Surface):
    win.fill(T.BG_DARK)

    # Subtle decorative chessboard pattern in background
    tile = 85
    bg_surf = pygame.Surface((T.WINDOW_WIDTH, T.WINDOW_HEIGHT), pygame.SRCALPHA)
    for r in range(T.WINDOW_HEIGHT // tile + 1):
        for c in range(T.WINDOW_WIDTH // tile + 1):
            if (r + c) % 2 == 0:
                pygame.draw.rect(bg_surf, (255, 235, 205, 8), (c * tile, r * tile, tile, tile))
    win.blit(bg_surf, (0, 0))

    # Central luxury card
    card_w, card_h = 520, 580
    card_rect = pygame.Rect((T.WINDOW_WIDTH - card_w) // 2, (T.WINDOW_HEIGHT - card_h) // 2, card_w, card_h)
    _draw_alpha_rect(win, (0, 0, 0, 120), (card_rect.x + 6, card_rect.y + 8, card_w, card_h), radius=20)
    pygame.draw.rect(win, T.BG_PANEL, card_rect, border_radius=18)
    pygame.draw.rect(win, T.BORDER_GOLD, card_rect, width=1, border_radius=18)

    # Emblem + Title
    icon_scaled = pygame.transform.smoothscale(king_icon, (64, 64))
    win.blit(icon_scaled, (card_rect.centerx - 32, card_rect.y + 24))

    title = fonts.title.render("Catur Klasik", True, T.TEXT_PRIMARY)
    sub = fonts.subtitle.render("Edisi Kayu Hangat & Strategi", True, T.TEXT_GOLD)
    win.blit(title, title.get_rect(center=(card_rect.centerx, card_rect.y + 112)))
    win.blit(sub, sub.get_rect(center=(card_rect.centerx, card_rect.y + 144)))

    pygame.draw.line(win, T.BORDER_SUBTLE, (card_rect.x + 48, card_rect.y + 168), (card_rect.right - 48, card_rect.y + 168))

    # Mode buttons
    bx = card_rect.x + 48
    bw = card_w - 96
    vs_ai_rect = draw_button(win, pygame.Rect(bx, card_rect.y + 186, bw, 48), "Main Melawan AI", fonts.h3, mouse_pos, variant="primary")
    vs_p_rect = draw_button(win, pygame.Rect(bx, card_rect.y + 244, bw, 44), "2 Pemain Lokal", fonts.body_bold, mouse_pos)
    load_rect = draw_button(
        win,
        pygame.Rect(bx, card_rect.y + 298, bw, 44),
        "Lanjutkan Permainan Tersimpan" if has_save else "Belum Ada Permainan Tersimpan",
        fonts.body_bold,
        mouse_pos,
        disabled=not has_save,
    )

    # AI Difficulty selector
    diff_lbl = fonts.small_bold.render("TINGKAT KESULITAN AI", True, T.TEXT_SECONDARY)
    win.blit(diff_lbl, (bx, card_rect.y + 362))
    diff_buttons = {}
    diffs = [("Mudah", DIFFICULTY_EASY), ("Sedang", DIFFICULTY_MEDIUM), ("Sulit", DIFFICULTY_HARD)]
    seg_w = (bw - 16) // 3
    for i, (label, depth) in enumerate(diffs):
        r = pygame.Rect(bx + i * (seg_w + 8), card_rect.y + 384, seg_w, 36)
        diff_buttons[depth] = draw_button(win, r, label, fonts.small_bold, mouse_pos, variant="segment", active=(ai_depth == depth), radius=8)

    # Time control selector
    time_lbl = fonts.small_bold.render("BATAS WAKTU PER PEMAIN", True, T.TEXT_SECONDARY)
    win.blit(time_lbl, (bx, card_rect.y + 434))
    time_buttons = {}
    times = [("5 Menit", 5), ("10 Menit", 10), ("15 Menit", 15), ("Tanpa Batas", 0)]
    t_w = (bw - 24) // 4
    for i, (label, mins) in enumerate(times):
        r = pygame.Rect(bx + i * (t_w + 8), card_rect.y + 456, t_w, 36)
        time_buttons[mins] = draw_button(win, r, label, fonts.small_bold, mouse_pos, variant="segment", active=(time_minutes == mins), radius=8)

    # Quit button
    quit_rect = draw_button(win, pygame.Rect(bx, card_rect.y + 512, bw, 40), "Keluar", fonts.body_bold, mouse_pos, variant="danger")

    return {
        "vs_ai": vs_ai_rect,
        "vs_player": vs_p_rect,
        "load": load_rect,
        "quit": quit_rect,
        "difficulties": diff_buttons,
        "times": time_buttons,
    }


def draw_promotion_modal(win, fonts: T.Fonts, mouse_pos, turn: str, pieces_dict: dict):
    _draw_alpha_rect(win, (14, 10, 8, 175), (0, 0, T.WINDOW_WIDTH, T.WINDOW_HEIGHT))

    mw, mh = 360, 170
    modal_rect = pygame.Rect(T.BOARD_X + (T.BOARD_SIZE - mw) // 2, T.BOARD_Y + (T.BOARD_SIZE - mh) // 2, mw, mh)
    pygame.draw.rect(win, T.BG_PANEL, modal_rect, border_radius=16)
    pygame.draw.rect(win, T.BORDER_GOLD, modal_rect, width=2, border_radius=16)

    title = fonts.h3.render("Promosi Pion", True, T.TEXT_GOLD)
    win.blit(title, title.get_rect(center=(modal_rect.centerx, modal_rect.y + 28)))

    choices = ['Q', 'R', 'B', 'N'] if turn == 'white' else ['q', 'r', 'b', 'n']
    labels = ["Menteri", "Benteng", "Gajah", "Kuda"]
    rects = []
    box_size = 72
    gap = 12
    start_x = modal_rect.centerx - (4 * box_size + 3 * gap) // 2
    y_pos = modal_rect.y + 56

    for i, pchar in enumerate(choices):
        r = pygame.Rect(start_x + i * (box_size + gap), y_pos, box_size, box_size)
        hovered = r.collidepoint(mouse_pos)
        pygame.draw.rect(win, T.BG_CARD_HOVER if hovered else T.BG_CARD, r, border_radius=10)
        pygame.draw.rect(win, T.BORDER_GOLD if hovered else T.BORDER_SUBTLE, r, width=2 if hovered else 1, border_radius=10)
        img = pygame.transform.smoothscale(pieces_dict[pchar], (58, 58))
        win.blit(img, img.get_rect(center=r.center))

        lbl = fonts.small.render(labels[i], True, T.TEXT_GOLD if hovered else T.TEXT_SECONDARY)
        win.blit(lbl, lbl.get_rect(center=(r.centerx, r.bottom + 14)))
        rects.append((pchar, r))

    return rects


def draw_game_over_modal(win, fonts: T.Fonts, mouse_pos, result: str):
    _draw_alpha_rect(win, (14, 10, 8, 185), (0, 0, T.WINDOW_WIDTH, T.WINDOW_HEIGHT))

    mw, mh = 420, 240
    modal_rect = pygame.Rect((T.WINDOW_WIDTH - mw) // 2, (T.WINDOW_HEIGHT - mh) // 2, mw, mh)
    _draw_alpha_rect(win, (0, 0, 0, 120), (modal_rect.x + 6, modal_rect.y + 8, mw, mh), radius=18)
    pygame.draw.rect(win, T.BG_PANEL, modal_rect, border_radius=18)
    pygame.draw.rect(win, T.BORDER_GOLD, modal_rect, width=2, border_radius=18)

    titles = {
        'white': ("Putih Menang!", "Skakmat yang gemilang."),
        'black': ("Hitam Menang!", "Skakmat yang gemilang."),
        'stalemate': ("Permainan Seri", "Berakhir dengan Stalemate."),
        'white_time': ("Putih Menang!", "Waktu pemain Hitam telah habis."),
        'black_time': ("Hitam Menang!", "Waktu pemain Putih telah habis."),
        'white_resigned': ("Hitam Menang!", "Pemain Putih memilih menyerah."),
        'black_resigned': ("Putih Menang!", "Pemain Hitam memilih menyerah."),
    }
    heading, subheading = titles.get(result, ("Permainan Selesai", ""))

    h_surf = fonts.h2.render(heading, True, T.TEXT_GOLD)
    s_surf = fonts.body.render(subheading, True, T.TEXT_SECONDARY)
    win.blit(h_surf, h_surf.get_rect(center=(modal_rect.centerx, modal_rect.y + 62)))
    win.blit(s_surf, s_surf.get_rect(center=(modal_rect.centerx, modal_rect.y + 102)))

    bw = 165
    again_rect = draw_button(win, pygame.Rect(modal_rect.centerx - bw - 8, modal_rect.bottom - 72, bw, 44), "Main Lagi", fonts.body_bold, mouse_pos, variant="primary")
    menu_rect = draw_button(win, pygame.Rect(modal_rect.centerx + 8, modal_rect.bottom - 72, bw, 44), "Menu Utama", fonts.body_bold, mouse_pos)

    return again_rect, menu_rect


def draw_toast(win, fonts: T.Fonts, message: str, alpha: int):
    if not message or alpha <= 0:
        return
    txt = fonts.body_bold.render(message, True, T.TEXT_PRIMARY)
    pad_x, pad_y = 20, 10
    w = txt.get_width() + pad_x * 2
    h = txt.get_height() + pad_y * 2
    x = T.BOARD_X + (T.BOARD_SIZE - w) // 2
    y = T.BOARD_Y + T.BOARD_SIZE - h - 16

    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(surf, (36, 27, 22, min(235, alpha)), (0, 0, w, h), border_radius=20)
    pygame.draw.rect(surf, (212, 168, 75, min(255, alpha)), (0, 0, w, h), width=1, border_radius=20)
    txt.set_alpha(alpha)
    surf.blit(txt, (pad_x, pad_y))
    win.blit(surf, (x, y))
