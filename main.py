"""Catur Klasik - Edisi Kayu Hangat & Strategi (Modernized Pygame Chess)."""

import copy
import json
import os
import sys
import threading
import pygame

import theme as T
from pieces_hd import load_all_pieces
from chess_engine import (
    DIFFICULTY_EASY,
    ai_move,
    check_game_over,
    find_king,
    format_move_san,
    get_legal_moves_for_piece,
    initial_board,
    initial_has_moved,
    is_in_check,
    is_valid_move,
)
from ui_components import (
    board_to_screen,
    draw_board_and_frame,
    draw_game_over_modal,
    draw_main_menu,
    draw_promotion_modal,
    draw_side_panel,
    draw_toast,
    screen_to_board,
)

SAVE_FILE = os.path.join(os.path.dirname(__file__), "savegame.json")
ANIMATION_DURATION_MS = 190
AI_THINK_DELAY_MS = 280


def ease_out_cubic(t: float) -> float:
    return 1.0 - pow(1.0 - t, 3)


def load_sounds():
    sounds = {}
    if not pygame.mixer.get_init():
        return sounds
    sound_dir = os.path.join(os.path.dirname(__file__), "assets", "sounds")
    mapping = {
        "move": "drop1.wav",
        "capture": "fall.wav",
        "check": "pickup.wav",
        "game_over": "win.wav",
    }
    for key, fname in mapping.items():
        path = os.path.join(sound_dir, fname)
        if os.path.exists(path):
            try:
                sounds[key] = pygame.mixer.Sound(path)
            except pygame.error:
                pass
    return sounds


class ChessApp:
    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass
        pygame.font.init()

        self.win = pygame.display.set_mode((T.WINDOW_WIDTH, T.WINDOW_HEIGHT))
        pygame.display.set_caption("Catur Klasik — Warm Wood Edition")
        self.clock = pygame.time.Clock()
        self.fonts = T.Fonts()

        self.pieces, self.mini_pieces = load_all_pieces(T.SQUARE_SIZE, mini_size=22)
        pygame.display.set_icon(self.pieces["K"])
        self.sounds = load_sounds()

        self.is_muted = False
        self.flipped = False
        self.game_state = "MENU"  # MENU | PLAYING | GAME_OVER
        self.game_mode = "VS_AI"
        self.ai_depth = DIFFICULTY_EASY
        self.time_minutes = 10

        self.toast_msg = ""
        self.toast_until = 0

        # Game state
        self.board = initial_board()
        self.turn = "white"
        self.selected_piece = None
        self.legal_moves = []
        self.last_move = None
        self.has_moved = initial_has_moved()
        self.white_captured = []
        self.black_captured = []
        self.move_log = []
        self.move_scroll = 0
        self.game_history = []
        self.pawn_promotion = False
        self.promotion_pos = None
        self.game_over_result = None
        self.is_check_sound_played = False

        self.white_time_left = 600.0
        self.black_time_left = 600.0
        self.last_tick = pygame.time.get_ticks()

        # Animation & Drag state
        self.is_animating = False
        self.anim_data = {}
        self.dragging = False
        self.drag_origin = None
        self.drag_piece = None

        # Non-blocking AI worker
        self.ai_turn_start = None
        self.ai_thread = None
        self.ai_result_move = None

    def play_sound(self, key: str):
        if self.is_muted or key not in self.sounds:
            return
        try:
            self.sounds[key].play()
        except pygame.error:
            pass

    def show_toast(self, msg: str, duration_ms: int = 2000):
        self.toast_msg = msg
        self.toast_until = pygame.time.get_ticks() + duration_ms

    def reset_game(self, mode: str, depth: int, time_minutes: int):
        self.game_mode = mode
        self.ai_depth = depth
        self.time_minutes = time_minutes

        self.board = initial_board()
        self.turn = "white"
        self.selected_piece = None
        self.legal_moves = []
        self.last_move = None
        self.has_moved = initial_has_moved()
        self.white_captured.clear()
        self.black_captured.clear()
        self.move_log.clear()
        self.move_scroll = 0
        self.game_history.clear()
        self.pawn_promotion = False
        self.promotion_pos = None
        self.game_over_result = None
        self.is_check_sound_played = False

        if time_minutes > 0:
            self.white_time_left = float(time_minutes * 60)
            self.black_time_left = float(time_minutes * 60)
        else:
            self.white_time_left = None
            self.black_time_left = None

        self.last_tick = pygame.time.get_ticks()
        self.is_animating = False
        self.dragging = False
        self.ai_turn_start = None
        self.ai_thread = None
        self.ai_result_move = None

        self.save_snapshot()

    def save_snapshot(self):
        self.game_history.append({
            "board": [r[:] for r in self.board],
            "turn": self.turn,
            "last_move": self.last_move,
            "has_moved": self.has_moved.copy(),
            "white_captured": self.white_captured[:],
            "black_captured": self.black_captured[:],
            "move_log": self.move_log[:],
            "white_time_left": self.white_time_left,
            "black_time_left": self.black_time_left,
        })

    def undo_move(self):
        if self.is_animating or self.ai_thread is not None or self.pawn_promotion:
            return
        steps = 2 if (self.game_mode == "VS_AI" and self.turn == "white" and len(self.game_history) > 2) else 1
        if len(self.game_history) <= steps:
            self.show_toast("Tidak ada langkah untuk dibatalkan.")
            return

        for _ in range(steps):
            self.game_history.pop()

        st = self.game_history[-1]
        self.board = [r[:] for r in st["board"]]
        self.turn = st["turn"]
        self.last_move = st["last_move"]
        self.has_moved = st["has_moved"].copy()
        self.white_captured = st["white_captured"][:]
        self.black_captured = st["black_captured"][:]
        self.move_log = st["move_log"][:]
        self.white_time_left = st["white_time_left"]
        self.black_time_left = st["black_time_left"]
        self.selected_piece = None
        self.legal_moves = []
        self.ai_turn_start = None
        self.is_check_sound_played = is_in_check(self.board, self.turn)
        self.scroll_to_bottom()
        self.show_toast("Langkah dibatalkan")

    def scroll_to_bottom(self):
        pairs = (len(self.move_log) + 1) // 2
        self.move_scroll = max(0, pairs - 10)

    def save_game_to_file(self):
        if not self.game_history:
            return
        st = self.game_history[-1]
        payload = {
            "board": st["board"],
            "turn": st["turn"],
            "last_move": st["last_move"],
            "has_moved": st["has_moved"],
            "white_captured_pieces": st["white_captured"],
            "black_captured_pieces": st["black_captured"],
            "move_log": st["move_log"],
            "white_time_left": st["white_time_left"],
            "black_time_left": st["black_time_left"],
            "game_mode": self.game_mode,
            "ai_depth": self.ai_depth,
            "time_minutes": self.time_minutes,
        }
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            self.show_toast("Permainan disimpan!")
        except IOError:
            self.show_toast("Gagal menyimpan permainan.")

    def load_game_from_file(self) -> bool:
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.board = [r[:] for r in data["board"]]
            self.turn = data["turn"]
            lm = data.get("last_move")
            self.last_move = (tuple(lm[0]), tuple(lm[1])) if lm else None
            self.has_moved = data["has_moved"]
            self.white_captured = data.get("white_captured_pieces", [])
            self.black_captured = data.get("black_captured_pieces", [])
            self.move_log = data.get("move_log", [])
            self.white_time_left = data.get("white_time_left")
            self.black_time_left = data.get("black_time_left")
            self.game_mode = data.get("game_mode", "VS_AI")
            self.ai_depth = data.get("ai_depth", DIFFICULTY_EASY)
            self.time_minutes = data.get("time_minutes", 10)

            self.game_history.clear()
            self.save_snapshot()
            self.selected_piece = None
            self.legal_moves = []
            self.pawn_promotion = False
            self.game_over_result = None
            self.last_tick = pygame.time.get_ticks()
            self.ai_turn_start = pygame.time.get_ticks() if (self.game_mode == "VS_AI" and self.turn == "black") else None
            self.scroll_to_bottom()
            self.show_toast("Permainan dimuat!")
            return True
        except (IOError, KeyError, json.JSONDecodeError):
            self.show_toast("File simpanan tidak valid.")
            return False

    def finalize_move(self, piece, old_pos, new_pos, is_capture, captured_piece):
        board_before = [r[:] for r in self.board]
        board_before[old_pos[0]][old_pos[1]] = piece

        # Update castling flags
        if piece == "K":
            self.has_moved["white_king"] = True
        elif piece == "k":
            self.has_moved["black_king"] = True
        elif piece == "R":
            if old_pos == (7, 0):
                self.has_moved["white_rook_a"] = True
            elif old_pos == (7, 7):
                self.has_moved["white_rook_h"] = True
        elif piece == "r":
            if old_pos == (0, 0):
                self.has_moved["black_rook_a"] = True
            elif old_pos == (0, 7):
                self.has_moved["black_rook_h"] = True

        # En passant
        is_en_passant = piece.lower() == "p" and old_pos[1] != new_pos[1] and self.board[new_pos[0]][new_pos[1]] == " "
        if is_en_passant:
            ep_cap = self.board[old_pos[0]][new_pos[1]]
            if ep_cap != " ":
                if piece.isupper():
                    self.black_captured.append(ep_cap)
                else:
                    self.white_captured.append(ep_cap)
            self.board[old_pos[0]][new_pos[1]] = " "
        elif is_capture and captured_piece != " ":
            if piece.isupper():
                self.black_captured.append(captured_piece)
            else:
                self.white_captured.append(captured_piece)

        # Castling rook shift
        is_castling = piece.lower() == "k" and abs(new_pos[1] - old_pos[1]) == 2
        if is_castling:
            if new_pos[1] == 6:
                self.board[old_pos[0]][5] = self.board[old_pos[0]][7]
                self.board[old_pos[0]][7] = " "
            else:
                self.board[old_pos[0]][3] = self.board[old_pos[0]][0]
                self.board[old_pos[0]][0] = " "

        self.board[new_pos[0]][new_pos[1]] = piece

        if is_capture or is_en_passant:
            self.play_sound("capture")
        else:
            self.play_sound("move")

        # Promotion check
        if piece.lower() == "p" and (new_pos[0] == 0 or new_pos[0] == 7):
            if self.game_mode == "VS_AI" and self.turn == "black":
                # AI auto-promotes to Queen
                self.board[new_pos[0]][new_pos[1]] = "q"
                promo_char = "q"
            else:
                self.pawn_promotion = True
                self.promotion_pos = new_pos
                self._pending_promo_ctx = (board_before, (old_pos, new_pos), is_capture, is_en_passant)
                self.last_move = (old_pos, new_pos)
                return
        else:
            promo_char = None

        next_turn = "black" if piece.isupper() else "white"
        new_last = (old_pos, new_pos)
        san = format_move_san(
            board_before,
            (old_pos, new_pos),
            is_capture,
            is_en_passant,
            is_castling,
            promo_char,
            self.board,
            next_turn,
            new_last,
            self.has_moved,
        )
        self.move_log.append(san)
        self.scroll_to_bottom()
        self.last_move = new_last
        self.turn = next_turn
        self.is_check_sound_played = False

        if self.game_mode == "VS_AI":
            self.ai_turn_start = pygame.time.get_ticks() if self.turn == "black" else None
        self.save_snapshot()

    def start_move(self, old_pos, new_pos, animate: bool = True):
        piece = self.board[old_pos[0]][old_pos[1]]
        captured = self.board[new_pos[0]][new_pos[1]]
        is_capture = captured != " "
        self.board[old_pos[0]][old_pos[1]] = " "
        self.selected_piece = None
        self.legal_moves = []

        if animate:
            self.is_animating = True
            self.anim_data = {
                "piece": piece,
                "old_pos": old_pos,
                "new_pos": new_pos,
                "start_time": pygame.time.get_ticks(),
                "is_capture": is_capture,
                "captured_piece": captured,
            }
        else:
            self.finalize_move(piece, old_pos, new_pos, is_capture, captured)

    def _run_ai_worker(self, board_snap, turn_snap, last_move_snap, has_moved_snap, depth):
        self.ai_result_move = ai_move(board_snap, turn_snap, last_move_snap, has_moved_snap, depth)

    def run(self):
        running = True
        menu_rects = {}
        panel_buttons = {}
        log_rect = pygame.Rect(0, 0, 0, 0)
        max_scroll = 0
        promo_rects = []
        over_rects = (pygame.Rect(0, 0, 0, 0), pygame.Rect(0, 0, 0, 0))

        while running:
            self.clock.tick(60)
            mouse_pos = pygame.mouse.get_pos()
            now = pygame.time.get_ticks()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if self.game_state == "PLAYING":
                        if event.key == pygame.K_z:
                            self.undo_move()
                        elif event.key == pygame.K_f:
                            self.flipped = not self.flipped
                        elif event.key == pygame.K_m:
                            self.is_muted = not self.is_muted
                        elif event.key == pygame.K_s:
                            self.save_game_to_file()
                        elif event.key == pygame.K_ESCAPE:
                            if self.selected_piece:
                                self.selected_piece = None
                                self.legal_moves = []
                            else:
                                self.game_state = "MENU"

                elif event.type == pygame.MOUSEWHEEL and self.game_state == "PLAYING":
                    if log_rect.collidepoint(mouse_pos):
                        self.move_scroll = max(0, min(max_scroll, self.move_scroll - event.y))

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.game_state == "MENU":
                        if menu_rects.get("vs_ai") and menu_rects["vs_ai"].collidepoint(mouse_pos):
                            self.reset_game("VS_AI", self.ai_depth, self.time_minutes)
                            self.game_state = "PLAYING"
                        elif menu_rects.get("vs_player") and menu_rects["vs_player"].collidepoint(mouse_pos):
                            self.reset_game("2_PLAYER", 0, self.time_minutes)
                            self.game_state = "PLAYING"
                        elif menu_rects.get("load") and menu_rects["load"].collidepoint(mouse_pos) and os.path.exists(SAVE_FILE):
                            if self.load_game_from_file():
                                self.game_state = "PLAYING"
                        elif menu_rects.get("quit") and menu_rects["quit"].collidepoint(mouse_pos):
                            running = False
                        else:
                            for d, rect in menu_rects.get("difficulties", {}).items():
                                if rect.collidepoint(mouse_pos):
                                    self.ai_depth = d
                            for m, rect in menu_rects.get("times", {}).items():
                                if rect.collidepoint(mouse_pos):
                                    self.time_minutes = m

                    elif self.game_state == "GAME_OVER":
                        again_rect, menu_btn_rect = over_rects
                        if again_rect.collidepoint(mouse_pos):
                            self.reset_game(self.game_mode, self.ai_depth, self.time_minutes)
                            self.game_state = "PLAYING"
                        elif menu_btn_rect.collidepoint(mouse_pos):
                            self.game_state = "MENU"

                    elif self.game_state == "PLAYING" and not self.is_animating:
                        if self.pawn_promotion:
                            for pchar, rect in promo_rects:
                                if rect.collidepoint(mouse_pos):
                                    pr, pc = self.promotion_pos
                                    self.board[pr][pc] = pchar
                                    self.pawn_promotion = False
                                    b_before, mv, is_cap, is_ep = self._pending_promo_ctx
                                    next_turn = "black" if self.turn == "white" else "white"
                                    san = format_move_san(
                                        b_before, mv, is_cap, is_ep, False, pchar,
                                        self.board, next_turn, mv, self.has_moved,
                                    )
                                    self.move_log.append(san)
                                    self.scroll_to_bottom()
                                    self.turn = next_turn
                                    self.is_check_sound_played = False
                                    if self.game_mode == "VS_AI":
                                        self.ai_turn_start = pygame.time.get_ticks() if self.turn == "black" else None
                                    self.play_sound("move")
                                    self.save_snapshot()
                                    break
                            continue

                        # Side panel buttons
                        if panel_buttons.get("undo") and panel_buttons["undo"].collidepoint(mouse_pos):
                            self.undo_move()
                            continue
                        if panel_buttons.get("flip") and panel_buttons["flip"].collidepoint(mouse_pos):
                            self.flipped = not self.flipped
                            continue
                        if panel_buttons.get("mute") and panel_buttons["mute"].collidepoint(mouse_pos):
                            self.is_muted = not self.is_muted
                            continue
                        if panel_buttons.get("save") and panel_buttons["save"].collidepoint(mouse_pos):
                            self.save_game_to_file()
                            continue
                        if panel_buttons.get("resign") and panel_buttons["resign"].collidepoint(mouse_pos) and self.ai_thread is None:
                            self.game_over_result = "white_resigned" if self.turn == "white" else "black_resigned"
                            self.game_state = "GAME_OVER"
                            self.play_sound("game_over")
                            continue
                        if panel_buttons.get("menu") and panel_buttons["menu"].collidepoint(mouse_pos):
                            self.game_state = "MENU"
                            continue

                        # Board click / drag start
                        can_human_move = (self.turn == "white") or (self.turn == "black" and self.game_mode == "2_PLAYER")
                        if can_human_move:
                            sq = screen_to_board(mouse_pos[0], mouse_pos[1], self.flipped)
                            if sq:
                                r, c = sq
                                piece = self.board[r][c]
                                is_own = piece != " " and ((self.turn == "white" and piece.isupper()) or (self.turn == "black" and piece.islower()))

                                if is_own:
                                    if self.selected_piece == sq:
                                        # Start drag on already selected piece
                                        self.dragging = True
                                        self.drag_origin = sq
                                        self.drag_piece = piece
                                    else:
                                        self.selected_piece = sq
                                        self.legal_moves = get_legal_moves_for_piece(self.board, sq, self.last_move, self.has_moved)
                                        self.dragging = True
                                        self.drag_origin = sq
                                        self.drag_piece = piece
                                elif self.selected_piece is not None:
                                    if sq in self.legal_moves:
                                        self.start_move(self.selected_piece, sq, animate=True)
                                    else:
                                        self.selected_piece = None
                                        self.legal_moves = []

                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    if self.dragging:
                        sq = screen_to_board(mouse_pos[0], mouse_pos[1], self.flipped)
                        origin = self.drag_origin
                        self.dragging = False
                        self.drag_origin = None
                        self.drag_piece = None
                        if sq and sq != origin and sq in self.legal_moves:
                            self.start_move(origin, sq, animate=False)

            # --- Update & Render ---
            if self.game_state == "MENU":
                menu_rects = draw_main_menu(
                    self.win,
                    self.fonts,
                    mouse_pos,
                    self.ai_depth,
                    self.time_minutes,
                    os.path.exists(SAVE_FILE),
                    self.pieces["K"],
                )

            elif self.game_state in ("PLAYING", "GAME_OVER"):
                if self.game_state == "PLAYING":
                    elapsed_ms = now - self.last_tick
                    self.last_tick = now
                    if not self.pawn_promotion:
                        if self.turn == "white" and self.white_time_left is not None:
                            self.white_time_left = max(0.0, self.white_time_left - elapsed_ms / 1000.0)
                        elif self.turn == "black" and self.black_time_left is not None:
                            self.black_time_left = max(0.0, self.black_time_left - elapsed_ms / 1000.0)

                    # AI turn management
                    if (
                        self.game_mode == "VS_AI"
                        and self.turn == "black"
                        and not self.is_animating
                        and not self.pawn_promotion
                    ):
                        if self.ai_thread is None and self.ai_turn_start is not None and (now - self.ai_turn_start) >= AI_THINK_DELAY_MS:
                            self.ai_result_move = None
                            self.ai_thread = threading.Thread(
                                target=self._run_ai_worker,
                                args=([r[:] for r in self.board], "black", self.last_move, self.has_moved.copy(), self.ai_depth),
                                daemon=True,
                            )
                            self.ai_thread.start()
                        elif self.ai_thread is not None and not self.ai_thread.is_alive():
                            self.ai_thread = None
                            self.ai_turn_start = None
                            if self.ai_result_move:
                                self.start_move(self.ai_result_move[0], self.ai_result_move[1], animate=True)

                    # Animation completion
                    if self.is_animating:
                        progress = min((now - self.anim_data["start_time"]) / ANIMATION_DURATION_MS, 1.0)
                        if progress >= 1.0:
                            self.is_animating = False
                            self.finalize_move(
                                self.anim_data["piece"],
                                self.anim_data["old_pos"],
                                self.anim_data["new_pos"],
                                self.anim_data["is_capture"],
                                self.anim_data["captured_piece"],
                            )

                    # Check & Game Over detection
                    if not self.is_animating and not self.pawn_promotion:
                        in_chk = is_in_check(self.board, self.turn)
                        if in_chk and not self.is_check_sound_played:
                            self.play_sound("check")
                            self.is_check_sound_played = True
                        winner = check_game_over(self.board, self.turn, self.last_move, self.has_moved, self.white_time_left, self.black_time_left)
                        if winner:
                            self.game_over_result = winner
                            self.game_state = "GAME_OVER"
                            self.play_sound("game_over")
                    else:
                        in_chk = False
                else:
                    in_chk = is_in_check(self.board, self.turn)

                # Render frame
                self.win.fill(T.BG_DARK)
                king_chk_pos = find_king(self.board, self.turn) if in_chk else None
                draw_board_and_frame(
                    self.win,
                    self.fonts,
                    self.flipped,
                    self.last_move,
                    self.selected_piece,
                    self.legal_moves,
                    self.board,
                    king_chk_pos,
                )

                # Draw pieces
                for r in range(8):
                    for c in range(8):
                        if self.dragging and self.drag_origin == (r, c):
                            continue
                        p = self.board[r][c]
                        if p != " ":
                            sx, sy = board_to_screen(r, c, self.flipped)
                            self.win.blit(self.pieces[p], (sx, sy))

                # Draw animating piece
                if self.is_animating:
                    t = ease_out_cubic(min((now - self.anim_data["start_time"]) / ANIMATION_DURATION_MS, 1.0))
                    ox, oy = board_to_screen(*self.anim_data["old_pos"], self.flipped)
                    nx, ny = board_to_screen(*self.anim_data["new_pos"], self.flipped)
                    cx = ox + (nx - ox) * t
                    cy = oy + (ny - oy) * t
                    self.win.blit(self.pieces[self.anim_data["piece"]], (cx, cy))

                # Draw dragged piece on top
                if self.dragging and self.drag_piece:
                    img = pygame.transform.smoothscale(self.pieces[self.drag_piece], (int(T.SQUARE_SIZE * 1.08), int(T.SQUARE_SIZE * 1.08)))
                    self.win.blit(img, img.get_rect(center=mouse_pos))

                ai_thinking = (self.game_mode == "VS_AI" and self.turn == "black" and self.game_state == "PLAYING")
                panel_buttons, max_scroll, log_rect = draw_side_panel(
                    self.win,
                    self.fonts,
                    mouse_pos,
                    self.turn,
                    self.game_mode,
                    self.ai_depth,
                    ai_thinking,
                    self.white_time_left,
                    self.black_time_left,
                    self.white_captured,
                    self.black_captured,
                    self.move_log,
                    self.move_scroll,
                    self.board,
                    self.mini_pieces,
                    self.flipped,
                    self.is_muted,
                    in_chk,
                )

                if self.pawn_promotion:
                    promo_rects = draw_promotion_modal(self.win, self.fonts, mouse_pos, self.turn, self.pieces)

                if self.game_state == "GAME_OVER":
                    over_rects = draw_game_over_modal(self.win, self.fonts, mouse_pos, self.game_over_result)

                if now < self.toast_until:
                    remaining = self.toast_until - now
                    alpha = 255 if remaining > 350 else int(255 * (remaining / 350))
                    draw_toast(self.win, self.fonts, self.toast_msg, alpha)

            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    ChessApp().run()