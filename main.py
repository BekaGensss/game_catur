import pygame
import random
import copy
import sys
import os
import json

# --- Konfigurasi Awal ---
pygame.init()
pygame.mixer.init()
pygame.font.init()

# Lebar dan Tinggi Papan + Panel Samping
PANEL_WIDTH = 200
WIDTH, HEIGHT = 600 + PANEL_WIDTH, 600
SQUARE_SIZE = 600 // 8
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess Game")

WHITE = (255, 255, 255)
BOARD_LIGHT = (238, 238, 210)
BOARD_DARK = (118, 150, 86)
HIGHLIGHT_COLOR = (255, 255, 102)
LEGAL_MOVE_COLOR = (0, 150, 0)
LAST_MOVE_COLOR = (255, 255, 170)
GAME_OVER_FONT = pygame.font.SysFont('Arial', 50, bold=True)
CHECK_FONT = pygame.font.SysFont('Arial', 30, bold=True)
PROMOTION_FONT = pygame.font.SysFont('Arial', 25)
PANEL_FONT = pygame.font.SysFont('Arial', 16)
TIMER_FONT = pygame.font.SysFont('Arial', 30, bold=True)
AI_DELAY_MS = 1000
ANIMATION_DURATION_MS = 200

TIME_LIMIT_MINUTES = 10
DIFFICULTY_EASY = 1
DIFFICULTY_MEDIUM = 2
DIFFICULTY_HARD = 3

# --- Nilai Bidak & Tabel Posisi Bidak (Piece-Square Tables) ---
PIECE_VALUES = {'p': 10, 'n': 30, 'b': 30, 'r': 50, 'q': 90, 'k': 900}

PAWN_PST = [
    [ 0,  0,  0,  0,  0,  0,  0,  0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [ 5,  5, 10, 25, 25, 10,  5,  5],
    [ 0,  0,  0, 20, 20,  0,  0,  0],
    [ 5, -5,-10,  0,  0,-10, -5,  5],
    [ 5, 10, 10,-20,-20, 10, 10,  5],
    [ 0,  0,  0,  0,  0,  0,  0,  0]
]

KNIGHT_PST = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20,  0,  0,  0,  0,-20,-40],
    [-30,  0, 10, 15, 15, 10,  0,-30],
    [-30,  5, 15, 20, 20, 15,  5,-30],
    [-30,  0, 15, 20, 20, 15,  0,-30],
    [-30,  5, 10, 15, 15, 10,  5,-30],
    [-40,-20,  0,  5,  5,  0,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50]
]

BISHOP_PST = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5, 10, 10,  5,  0,-10],
    [-10,  5,  5, 10, 10,  5,  5,-10],
    [-10,  0, 10, 10, 10, 10,  0,-10],
    [-10, 10, 10, 10, 10, 10, 10,-10],
    [-10,  5,  0,  0,  0,  0,  5,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20]
]

ROOK_PST = [
    [ 0,  0,  0,  0,  0,  0,  0,  0],
    [ 5, 10, 10, 10, 10, 10, 10,  5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [ 0,  0,  0,  5,  5,  0,  0,  0]
]

QUEEN_PST = [
    [-20,-10,-10, -5, -5,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5,  5,  5,  5,  0,-10],
    [-5,  0,  5,  5,  5,  5,  0, -5],
    [ 0,  0,  5,  5,  5,  5,  0, -5],
    [-10,  5,  5,  5,  5,  5,  0,-10],
    [-10,  0,  5,  0,  0,  0,  0,-10],
    [-20,-10,-10, -5, -5,-10,-10,-20]
]

KING_PST = [
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-20,-30,-30,-40,-40,-30,-30,-20],
    [-10,-20,-20,-20,-20,-20,-20,-10],
    [ 20, 20,  0,  0,  0,  0, 20, 20],
    [ 20, 30, 10,  0,  0, 10, 30, 20]
]

# --- Memuat Gambar dan Suara ---
PIECES = {}
SOUNDS = {}

def load_pieces():
    pieces_map = {
        'r': 'black_rook.png', 'n': 'black_knight.png', 'b': 'black_bishop.png',
        'q': 'black_queen.png', 'k': 'black_king.png', 'p': 'black_pawn.png',
        'R': 'white_rook.png', 'N': 'white_knight.png', 'B': 'white_bishop.png',
        'Q': 'white_queen.png', 'K': 'white_king.png', 'P': 'white_pawn.png',
    }
    try:
        for piece, file_name in pieces_map.items():
            image_path = os.path.join('assets', file_name)
            image = pygame.image.load(image_path).convert_alpha()
            PIECES[piece] = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))
        print("Semua gambar bidak berhasil dimuat.")
    except pygame.error as e:
        print(f"Error saat memuat gambar: {e}")
        print("Pastikan folder 'assets' dan gambar-gambar bidak sudah tersedia.")
        pygame.quit()
        sys.exit()

def load_sounds():
    try:
        base_dir = os.path.dirname(__file__)
        sound_dir = os.path.join(base_dir, 'assets', 'sounds')

        SOUNDS['move'] = pygame.mixer.Sound(os.path.join(sound_dir, 'drop1.wav'))
        SOUNDS['capture'] = pygame.mixer.Sound(os.path.join(sound_dir, 'fall.wav'))
        SOUNDS['check'] = pygame.mixer.Sound(os.path.join(sound_dir, 'pickup.wav'))
        SOUNDS['game_over'] = pygame.mixer.Sound(os.path.join(sound_dir, 'win.wav'))
        
        print("Semua efek suara berhasil dimuat.")
    except pygame.error as e:
        print(f"Error saat memuat suara: {e}")
        print("Pastikan folder 'assets/sounds' dan file suara sudah tersedia.")
        
def draw_board(win):
    for row in range(8):
        for col in range(8):
            color = BOARD_LIGHT if (row + col) % 2 == 0 else BOARD_DARK
            pygame.draw.rect(win, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

def draw_pieces(win, board, animating_piece_data=None):
    for row in range(8):
        for col in range(8):
            if animating_piece_data and (row, col) == animating_piece_data['old_pos']:
                continue
            piece = board[row][col]
            if piece != " ":
                win.blit(PIECES[piece], (col * SQUARE_SIZE, row * SQUARE_SIZE))

def draw_panel_ui(win, turn, white_captured, black_captured, white_time, black_time, ai_is_thinking):
    panel_x = 600
    win.fill((50, 50, 50), pygame.Rect(panel_x, 0, PANEL_WIDTH, HEIGHT))
    
    # --- POSISI BARU UNTUK TEKS GILIRAN ---
    y_turn_text = 280
    turn_text = ""
    if turn == 'white':
        turn_text = "GILIRAN PUTIH"
    elif turn == 'black' and not ai_is_thinking:
        turn_text = "GILIRAN HITAM"
    elif turn == 'black' and ai_is_thinking:
        turn_text = "AI BERPIKIR..."

    turn_text_surface = CHECK_FONT.render(turn_text, True, (255, 255, 255))
    turn_text_rect = turn_text_surface.get_rect(center=(panel_x + PANEL_WIDTH // 2, y_turn_text))
    win.blit(turn_text_surface, turn_text_rect)

    # Waktu
    white_time_text = f"{int(white_time // 60):02}:{int(white_time % 60):02}"
    black_time_text = f"{int(black_time // 60):02}:{int(black_time % 60):02}"
    
    white_color = (255, 255, 255)
    black_color = (255, 255, 255)
    white_bg_color = (50, 50, 50)
    black_bg_color = (50, 50, 50)
    
    if turn == 'white':
        white_bg_color = (100, 100, 100)
    else:
        black_bg_color = (100, 100, 100)
        
    white_timer_rect = pygame.Rect(panel_x + 10, 10, PANEL_WIDTH - 20, 40)
    black_timer_rect = pygame.Rect(panel_x + 10, HEIGHT - 50, PANEL_WIDTH - 20, 40)

    pygame.draw.rect(win, white_bg_color, white_timer_rect)
    pygame.draw.rect(win, black_bg_color, black_timer_rect)

    white_timer_surface = TIMER_FONT.render(white_time_text, True, white_color)
    black_timer_surface = TIMER_FONT.render(black_time_text, True, black_color)

    win.blit(white_timer_surface, white_timer_rect.move(10, 5))
    win.blit(black_timer_surface, black_timer_rect.move(10, 5))
    
    # Bidak yang dimakan
    y_offset_white = 70
    text_white = PANEL_FONT.render("Bidak Putih Dimakan:", True, (255, 255, 255))
    win.blit(text_white, (panel_x + 10, y_offset_white))
    x_offset = panel_x + 10
    y_offset_white += 30
    for i, piece in enumerate(white_captured):
        win.blit(pygame.transform.scale(PIECES[piece], (SQUARE_SIZE // 2, SQUARE_SIZE // 2)), (x_offset + (i % 6) * (SQUARE_SIZE // 2 + 5), y_offset_white + (i // 6) * (SQUARE_SIZE // 2 + 5)))

    y_offset_black = y_offset_white + 80
    text_black = PANEL_FONT.render("Bidak Hitam Dimakan:", True, (255, 255, 255))
    win.blit(text_black, (panel_x + 10, y_offset_black))
    x_offset = panel_x + 10
    y_offset_black += 30
    for i, piece in enumerate(black_captured):
        win.blit(pygame.transform.scale(PIECES[piece], (SQUARE_SIZE // 2, SQUARE_SIZE // 2)), (x_offset + (i % 6) * (SQUARE_SIZE // 2 + 5), y_offset_black + (i // 6) * (SQUARE_SIZE // 2 + 5)))

def draw_move_log(win, move_log):
    panel_x = 600
    y_offset = 350
    text_log = PANEL_FONT.render("Log Gerakan:", True, (255, 255, 255))
    win.blit(text_log, (panel_x + 10, y_offset))
    y_offset += 25
    
    if move_log:
        last_move = move_log[-1]
        text_move = PANEL_FONT.render(f" {last_move}", True, (255, 255, 255))
        win.blit(text_move, (panel_x + 10, y_offset))

def draw_in_game_buttons(win):
    panel_x = 600
    button_rects = {}
    
    undo_rect = pygame.Rect(panel_x + 10, HEIGHT - 120, 100, 40)
    pygame.draw.rect(win, (150, 150, 150), undo_rect)
    text = PANEL_FONT.render("Undo", True, (0, 0, 0))
    text_rect = text.get_rect(center=undo_rect.center)
    win.blit(text, text_rect)
    button_rects['undo'] = undo_rect

    save_rect = pygame.Rect(panel_x + 120, HEIGHT - 120, 100, 40)
    pygame.draw.rect(win, (150, 150, 150), save_rect)
    text = PANEL_FONT.render("Simpan", True, (0, 0, 0))
    text_rect = text.get_rect(center=save_rect.center)
    win.blit(text, text_rect)
    button_rects['save'] = save_rect

    resign_rect = pygame.Rect(panel_x + 10, HEIGHT - 170, 210, 40)
    pygame.draw.rect(win, (200, 50, 50), resign_rect)
    text = PANEL_FONT.render("Menyerah", True, (0, 0, 0))
    text_rect = text.get_rect(center=resign_rect.center)
    win.blit(text, text_rect)
    button_rects['resign'] = resign_rect
    
    return button_rects

def draw_menu(win, current_ai_depth):
    win.fill((50, 50, 50))
    title_text = GAME_OVER_FONT.render("Chess Game", True, WHITE)
    title_rect = title_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 200))
    win.blit(title_text, title_rect)
    
    vs_ai_button_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 - 80, 250, 50)
    pygame.draw.rect(win, (0, 150, 0), vs_ai_button_rect)
    vs_ai_text = CHECK_FONT.render("Mulai vs. AI", True, WHITE)
    vs_ai_text_rect = vs_ai_text.get_rect(center=vs_ai_button_rect.center)
    win.blit(vs_ai_text, vs_ai_text_rect)
    
    vs_player_button_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 - 10, 250, 50)
    pygame.draw.rect(win, (0, 150, 150), vs_player_button_rect)
    vs_player_text = CHECK_FONT.render("Mulai 2-Pemain", True, WHITE)
    vs_player_text_rect = vs_player_text.get_rect(center=vs_player_button_rect.center)
    win.blit(vs_player_text, vs_player_text_rect)
    
    load_game_button_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 + 50, 250, 50)
    pygame.draw.rect(win, (100, 100, 100), load_game_button_rect)
    load_game_text = CHECK_FONT.render("Muat Permainan", True, WHITE)
    load_game_text_rect = load_game_text.get_rect(center=load_game_button_rect.center)
    win.blit(load_game_text, load_game_text_rect)
    
    difficulty_text = PANEL_FONT.render("Tingkat Kesulitan AI:", True, WHITE)
    win.blit(difficulty_text, (WIDTH // 2 - 100, HEIGHT // 2 + 110))
    
    difficulty_buttons = {
        "Mudah": (DIFFICULTY_EASY, pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 135, 90, 40)),
        "Sedang": (DIFFICULTY_MEDIUM, pygame.Rect(WIDTH // 2 - 45, HEIGHT // 2 + 135, 90, 40)),
        "Sulit": (DIFFICULTY_HARD, pygame.Rect(WIDTH // 2 + 60, HEIGHT // 2 + 135, 90, 40))
    }
    
    for text, (depth, rect) in difficulty_buttons.items():
        color = (100, 100, 100)
        if current_ai_depth == depth:
            color = (0, 200, 0)
        pygame.draw.rect(win, color, rect)
        text_surface = PANEL_FONT.render(text, True, WHITE)
        text_rect = text_surface.get_rect(center=rect.center)
        win.blit(text_surface, text_rect)
        
    quit_button_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 + 200, 250, 50)
    pygame.draw.rect(win, (150, 0, 0), quit_button_rect)
    quit_text = CHECK_FONT.render("Keluar", True, WHITE)
    quit_text_rect = quit_text.get_rect(center=quit_button_rect.center)
    win.blit(quit_text, quit_text_rect)
    
    return vs_ai_button_rect, vs_player_button_rect, quit_button_rect, difficulty_buttons, load_game_button_rect

def draw_game_over(win, winner, return_to_menu_rect):
    win.fill((0, 0, 0, 150), rect=(0, 0, WIDTH, HEIGHT))
    
    if winner == 'stalemate':
        text = GAME_OVER_FONT.render("STALEMATE (SERI)!", True, (255, 0, 0))
    elif winner == 'white_time':
        text = GAME_OVER_FONT.render("HITAM MENANG (Waktu Putih Habis)!", True, (255, 0, 0))
    elif winner == 'black_time':
        text = GAME_OVER_FONT.render("PUTIH MENANG (Waktu Hitam Habis)!", True, (255, 0, 0))
    elif winner == 'white_resigned':
        text = GAME_OVER_FONT.render("PUTIH MENYERAH! HITAM MENANG!", True, (255, 0, 0))
    elif winner == 'black_resigned':
        text = GAME_OVER_FONT.render("HITAM MENYERAH! PUTIH MENANG!", True, (255, 0, 0))
    else:
        text = GAME_OVER_FONT.render(f"Pemenang: {winner.upper()}!", True, (255, 0, 0))
        
    text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
    win.blit(text, text_rect)
    
    pygame.draw.rect(win, (150, 150, 150), return_to_menu_rect)
    text = CHECK_FONT.render("Kembali ke Menu", True, (0, 0, 0))
    text_rect = text.get_rect(center=return_to_menu_rect.center)
    win.blit(text, text_rect)


def is_path_blocked(board, old_pos, new_pos):
    old_row, old_col = old_pos
    new_row, new_col = new_pos
    dr = new_row - old_row
    dc = new_col - old_col
    
    if dr != 0 and dc != 0 and abs(dr) != abs(dc) and not ((abs(dr) == 2 and abs(dc) == 1) or (abs(dr) == 1 and abs(dc) == 2)):
        return False
    
    step_r = dr // abs(dr) if dr != 0 else 0
    step_c = dc // abs(dc) if dc != 0 else 0
    r, c = old_row + step_r, old_col + step_c
    while r != new_row or c != new_col:
        if board[r][c] != " ":
            return True
        r += step_r
        c += step_c
    return False

def find_king(board, turn):
    king = 'K' if turn == 'white' else 'k'
    for r in range(8):
        for c in range(8):
            if board[r][c] == king:
                return (r, c)
    return None

def is_in_check(board, turn):
    king_pos = find_king(board, turn)
    if not king_pos: return False
    
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != " " and ((piece.isupper() and turn == 'black') or (piece.islower() and turn == 'white')):
                if is_valid_move_without_check(board, piece, (r, c), king_pos, None):
                    return True
    return False

def is_square_attacked(board, pos, turn_to_check):
    opponent_turn = 'white' if turn_to_check == 'black' else 'black'
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != " " and ((piece.isupper() and opponent_turn == 'white') or (piece.islower() and opponent_turn == 'black')):
                if is_valid_move_without_check(board, piece, (r, c), pos, None):
                    return True
    return False

def is_valid_move_without_check(board, piece, old_pos, new_pos, last_move):
    old_row, old_col = old_pos
    new_row, new_col = new_pos
    
    if not (0 <= new_row < 8 and 0 <= new_col < 8):
        return False
    
    target_piece = board[new_row][new_col]
    is_white_piece = piece.isupper()
    is_white_target = target_piece.isupper()
    if target_piece != " " and is_white_piece == is_white_target:
        return False
    piece_type = piece.lower()
    
    if piece_type == 'p':
        if is_white_piece:
            if new_col == old_col and target_piece == " ":
                if new_row == old_row - 1: return True
                if old_row == 6 and new_row == 4 and board[5][old_col] == " ": return True
            if abs(new_col - old_col) == 1 and new_row == old_row - 1 and target_piece != " " and target_piece.islower(): return True
            if abs(new_col - old_col) == 1 and new_row == old_row - 1 and target_piece == " ":
                if last_move and board[old_row][new_col].islower() and board[old_row][new_col].lower() == 'p' and last_move[0] == (old_row - 2, new_col) and last_move[1] == (old_row, new_col):
                    return True
        else:
            if new_col == old_col and target_piece == " ":
                if new_row == old_row + 1: return True
                if old_row == 1 and new_row == 3 and board[2][old_col] == " ": return True
            if abs(new_col - old_col) == 1 and new_row == old_row + 1 and target_piece != " " and target_piece.isupper(): return True
            if abs(new_col - old_col) == 1 and new_row == old_row + 1 and target_piece == " ":
                if last_move and board[old_row][new_col].isupper() and board[old_row][new_col].lower() == 'p' and last_move[0] == (old_row + 2, new_col) and last_move[1] == (old_row, new_col):
                    return True
    elif piece_type == 'r':
        if (old_row == new_row or old_col == new_col) and not is_path_blocked(board, old_pos, new_pos): return True
    elif piece_type == 'n':
        dr = abs(old_row - new_row)
        dc = abs(old_col - new_col)
        if (dr == 2 and dc == 1) or (dr == 1 and dc == 2): return True
    elif piece_type == 'b':
        if abs(old_row - new_row) == abs(old_col - new_col) and not is_path_blocked(board, old_pos, new_pos): return True
    elif piece_type == 'q':
        if (old_row == new_row or old_col == new_col or abs(old_row - new_row) == abs(old_col - new_col)) and not is_path_blocked(board, old_pos, new_pos): return True
    elif piece_type == 'k':
        if abs(old_row - new_row) <= 1 and abs(old_col - new_col) <= 1: return True
    return False

def is_valid_move(board, piece, old_pos, new_pos, last_move, has_moved_data):
    if not is_valid_move_without_check(board, piece, old_pos, new_pos, last_move):
        if piece.lower() == 'k' and is_castling_possible(board, piece, old_pos, new_pos, has_moved_data):
            pass
        else:
            return False
    
    temp_board = copy.deepcopy(board)
    temp_piece = temp_board[old_pos[0]][old_pos[1]]
    
    is_en_passant = temp_piece.lower() == 'p' and old_pos[1] != new_pos[1] and board[new_pos[0]][new_pos[1]] == " "
    if is_en_passant:
        temp_board[old_pos[0]][new_pos[1]] = " "
    
    temp_board[new_pos[0]][new_pos[1]] = temp_piece
    temp_board[old_pos[0]][old_pos[1]] = " "

    is_castling = temp_piece.lower() == 'k' and abs(new_pos[1] - old_pos[1]) == 2
    if is_castling:
        if new_pos[1] == 6:
            temp_board[new_pos[0]][5] = temp_board[new_pos[0]][7]
            temp_board[new_pos[0]][7] = " "
        else:
            temp_board[new_pos[0]][3] = temp_board[new_pos[0]][0]
            temp_board[new_pos[0]][0] = " "

    if is_in_check(temp_board, 'white' if piece.isupper() else 'black'):
        return False
    return True

def is_castling_possible(board, piece, old_pos, new_pos, has_moved_data):
    old_row, old_col = old_pos
    new_row, new_col = new_pos
    is_white = piece.isupper()

    if piece.lower() != 'k' or abs(new_col - old_col) != 2 or new_row != old_row:
        return False
        
    if is_white:
        if has_moved_data['white_king'] or is_in_check(board, 'white'): return False
        if new_col == 6:
            if has_moved_data['white_rook_h']: return False
            if is_path_blocked(board, old_pos, (old_row, 7)) or is_square_attacked(board, (old_row, 5), 'white') or is_square_attacked(board, (old_row, 6), 'white'): return False
        elif new_col == 2:
            if has_moved_data['white_rook_a']: return False
            if is_path_blocked(board, old_pos, (old_row, 0)) or board[old_row][1] != " " or is_square_attacked(board, (old_row, 3), 'white') or is_square_attacked(board, (old_row, 2), 'white'): return False
        return True
    else:
        if has_moved_data['black_king'] or is_in_check(board, 'black'): return False
        if new_col == 6:
            if has_moved_data['black_rook_h']: return False
            if is_path_blocked(board, old_pos, (old_row, 7)) or is_square_attacked(board, (old_row, 5), 'black') or is_square_attacked(board, (old_row, 6), 'black'): return False
        elif new_col == 2:
            if has_moved_data['black_rook_a']: return False
            if is_path_blocked(board, old_pos, (old_row, 0)) or board[old_row][1] != " " or is_square_attacked(board, (old_row, 3), 'black') or is_square_attacked(board, (old_row, 2), 'black'): return False
        return True
    return False

def evaluation_function(board):
    score = 0
    
    for row in range(8):
        for col in range(8):
            piece = board[row][col]
            if piece == 'p': score -= (PIECE_VALUES['p'] + PAWN_PST[7-row][col])
            elif piece == 'n': score -= (PIECE_VALUES['n'] + KNIGHT_PST[7-row][col])
            elif piece == 'b': score -= (PIECE_VALUES['b'] + BISHOP_PST[7-row][col])
            elif piece == 'r': score -= (PIECE_VALUES['r'] + ROOK_PST[7-row][col])
            elif piece == 'q': score -= (PIECE_VALUES['q'] + QUEEN_PST[7-row][col])
            elif piece == 'k': score -= (PIECE_VALUES['k'] + KING_PST[7-row][col])
            elif piece == 'P': score += (PIECE_VALUES['p'] + PAWN_PST[row][col])
            elif piece == 'N': score += (PIECE_VALUES['n'] + KNIGHT_PST[row][col])
            elif piece == 'B': score += (PIECE_VALUES['b'] + BISHOP_PST[row][col])
            elif piece == 'R': score += (PIECE_VALUES['r'] + ROOK_PST[row][col])
            elif piece == 'Q': score += (PIECE_VALUES['q'] + QUEEN_PST[row][col])
            elif piece == 'K': score += (PIECE_VALUES['k'] + KING_PST[row][col])
            
    return score

def minimax(board, depth, alpha, beta, is_maximizing_player, turn, last_move, has_moved_data, white_time, black_time):
    game_state = check_game_over(board, turn, last_move, has_moved_data, white_time, black_time)
    if depth == 0 or game_state:
        if game_state == 'stalemate': return 0
        if game_state == ('white' if is_maximizing_player else 'black'): return -1000000 
        if game_state == ('black' if is_maximizing_player else 'white'): return 1000000
        return evaluation_function(board)

    if is_maximizing_player:
        max_eval = -sys.maxsize
        all_moves = get_all_legal_moves(board, 'white', last_move, has_moved_data)
        if not all_moves:
            return 0 if not is_in_check(board, 'white') else -1000000
        for move in all_moves:
            old_pos, new_pos = move
            temp_board = copy.deepcopy(board)
            temp_has_moved = copy.deepcopy(has_moved_data)
            
            piece_to_move = temp_board[old_pos[0]][old_pos[1]]
            
            if piece_to_move == 'K': temp_has_moved['white_king'] = True
            if piece_to_move == 'R':
                if old_pos == (7, 0): temp_has_moved['white_rook_a'] = True
                if old_pos == (7, 7): temp_has_moved['white_rook_h'] = True

            is_en_passant = piece_to_move.lower() == 'p' and old_pos[1] != new_pos[1] and temp_board[new_pos[0]][new_pos[1]] == " "
            if is_en_passant: temp_board[old_pos[0]][new_pos[1]] = " "
            
            temp_board[new_pos[0]][new_pos[1]] = piece_to_move
            temp_board[old_pos[0]][old_pos[1]] = " "
            
            if piece_to_move.lower() == 'p' and new_pos[0] == 0:
                temp_board[new_pos[0]][new_pos[1]] = 'Q'
                
            new_last_move = move if piece_to_move.lower() == 'p' and abs(old_pos[0] - new_pos[0]) == 2 else None
            
            eval = minimax(temp_board, depth - 1, alpha, beta, False, 'black', new_last_move, temp_has_moved, white_time, black_time)
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = sys.maxsize
        all_moves = get_all_legal_moves(board, 'black', last_move, has_moved_data)
        if not all_moves:
            return 0 if not is_in_check(board, 'black') else 1000000
        for move in all_moves:
            old_pos, new_pos = move
            temp_board = copy.deepcopy(board)
            temp_has_moved = copy.deepcopy(has_moved_data)
            
            piece_to_move = temp_board[old_pos[0]][old_pos[1]]
            
            if piece_to_move == 'k': temp_has_moved['black_king'] = True
            if piece_to_move == 'r':
                if old_pos == (0, 0): temp_has_moved['black_rook_a'] = True
                if old_pos == (0, 7): temp_has_moved['black_rook_h'] = True

            is_en_passant = piece_to_move.lower() == 'p' and old_pos[1] != new_pos[1] and temp_board[new_pos[0]][new_pos[1]] == " "
            if is_en_passant: temp_board[old_pos[0]][new_pos[1]] = " "
            
            temp_board[new_pos[0]][new_pos[1]] = piece_to_move
            temp_board[old_pos[0]][old_pos[1]] = " "
            
            if piece_to_move.lower() == 'p' and new_pos[0] == 7:
                temp_board[new_pos[0]][new_pos[1]] = 'q'

            new_last_move = move if piece_to_move.lower() == 'p' and abs(old_pos[0] - new_pos[0]) == 2 else None

            eval = minimax(temp_board, depth - 1, alpha, beta, True, 'white', new_last_move, temp_has_moved, white_time, black_time)
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break
        return min_eval

def get_all_legal_moves(board, turn, last_move, has_moved_data):
    legal_moves = []
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            is_correct_turn = (turn == 'white' and piece.isupper()) or (turn == 'black' and piece.islower())
            if piece != " " and is_correct_turn:
                for new_r in range(8):
                    for new_c in range(8):
                        if is_valid_move(board, piece, (r, c), (new_r, new_c), last_move, has_moved_data):
                            legal_moves.append(((r, c), (new_r, new_c)))
    return legal_moves

def ai_move(board, turn, last_move, has_moved_data, white_time, black_time, ai_depth):
    best_move = None
    best_eval = sys.maxsize
    all_moves = get_all_legal_moves(board, turn, last_move, has_moved_data)
    
    if not all_moves:
        return None
    
    random.shuffle(all_moves)
    
    for move in all_moves:
        old_pos, new_pos = move
        temp_board = copy.deepcopy(board)
        temp_has_moved = copy.deepcopy(has_moved_data)

        piece_to_move = temp_board[old_pos[0]][old_pos[1]]
        
        if piece_to_move == 'k': temp_has_moved['black_king'] = True
        if piece_to_move == 'r':
            if old_pos == (0, 0): temp_has_moved['black_rook_a'] = True
            if old_pos == (0, 7): temp_has_moved['black_rook_h'] = True
            
        is_en_passant = piece_to_move.lower() == 'p' and old_pos[1] != new_pos[1] and temp_board[new_pos[0]][new_pos[1]] == " "
        if is_en_passant: temp_board[old_pos[0]][new_pos[1]] = " "
        
        temp_board[new_pos[0]][new_pos[1]] = piece_to_move
        temp_board[old_pos[0]][old_pos[1]] = " "
        
        if piece_to_move.lower() == 'p' and new_pos[0] == 7:
                temp_board[new_pos[0]][new_pos[1]] = 'q'

        new_last_move = move if piece_to_move.lower() == 'p' and abs(old_pos[0] - new_pos[0]) == 2 else None
        
        eval = minimax(temp_board, ai_depth - 1, -sys.maxsize, sys.maxsize, True, 'white', new_last_move, temp_has_moved, white_time, black_time)
        
        if eval < best_eval:
            best_eval = eval
            best_move = move
            
    return best_move

def check_game_over(board, turn, last_move, has_moved_data, white_time, black_time):
    if not find_king(board, 'white' if turn == 'black' else 'black'):
        return 'white' if turn == 'white' else 'black'
    
    if white_time <= 0: return 'black_time'
    if black_time <= 0: return 'white_time'
    
    legal_moves = get_all_legal_moves(board, turn, last_move, has_moved_data)
    if not legal_moves:
        if is_in_check(board, turn):
            return 'white' if turn == 'black' else 'black'
        else:
            return 'stalemate'
    return None

def draw_promotion_choices_ui(win, turn, promotion_pos):
    promo_row, promo_col = promotion_pos
    is_white = (turn == 'white')
    pieces = ['Q', 'R', 'B', 'N'] if is_white else ['q', 'r', 'b', 'n']
    
    y_start = (promo_row - 3) * SQUARE_SIZE if promo_row >= 4 else (promo_row + 1) * SQUARE_SIZE
    
    rects = []
    for i, piece_type in enumerate(pieces):
        x_pos = promo_col * SQUARE_SIZE
        y_pos = y_start + i * SQUARE_SIZE
        rect = pygame.Rect(x_pos, y_pos, SQUARE_SIZE, SQUARE_SIZE)
        rects.append(rect)
        pygame.draw.rect(win, (200, 200, 200), rect)
        win.blit(PIECES[piece_type], (x_pos, y_pos))
        
    return rects

def main():
    run = True
    clock = pygame.time.Clock()
    
    game_state = "MENU"
    
    selected_piece = None
    turn = 'white'
    game_over = False
    pawn_promotion = False
    promotion_pos = None
    ai_turn_start_time = None
    last_move = None
    has_moved = {
        'white_king': False, 'black_king': False,
        'white_rook_a': False, 'white_rook_h': False,
        'black_rook_a': False, 'black_rook_h': False,
    }
    is_check_sound_played = False
    
    white_captured_pieces = []
    black_captured_pieces = []
    move_log = []
    game_history = []
    game_mode = "VS_AI"
    ai_depth = DIFFICULTY_EASY
    
    white_time_left = TIME_LIMIT_MINUTES * 60
    black_time_left = TIME_LIMIT_MINUTES * 60
    last_tick_time = pygame.time.get_ticks()
    
    board = [
        ["r", "n", "b", "q", "k", "b", "n", "r"],
        ["p", "p", "p", "p", "p", "p", "p", "p"],
        [" ", " ", " ", " ", " ", " ", " ", " "],
        [" ", " ", " ", " ", " ", " ", " ", " "],
        [" ", " ", " ", " ", " ", " ", " ", " "],
        [" ", " ", " ", " ", " ", " ", " ", " "],
        ["P", "P", "P", "P", "P", "P", "P", "P"],
        ["R", "N", "B", "Q", "K", "B", "N", "R"],
    ]
    
    def reset_game(mode, depth):
        nonlocal selected_piece, turn, game_over, pawn_promotion, promotion_pos, ai_turn_start_time, last_move, has_moved, is_check_sound_played, white_captured_pieces, black_captured_pieces, move_log, game_history, board, game_mode, white_time_left, black_time_left, last_tick_time, ai_depth
        
        game_mode = mode
        ai_depth = depth
        selected_piece = None
        turn = 'white'
        game_over = False
        pawn_promotion = False
        promotion_pos = None
        ai_turn_start_time = None
        last_move = None
        has_moved = {
            'white_king': False, 'black_king': False,
            'white_rook_a': False, 'white_rook_h': False,
            'black_rook_a': False, 'black_rook_h': False,
        }
        is_check_sound_played = False
        white_captured_pieces.clear()
        black_captured_pieces.clear()
        move_log.clear()
        game_history.clear()
        
        board = [
            ["r", "n", "b", "q", "k", "b", "n", "r"],
            ["p", "p", "p", "p", "p", "p", "p", "p"],
            [" ", " ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " ", " "],
            ["P", "P", "P", "P", "P", "P", "P", "P"],
            ["R", "N", "B", "Q", "K", "B", "N", "R"],
        ]
        
        white_time_left = TIME_LIMIT_MINUTES * 60
        black_time_left = TIME_LIMIT_MINUTES * 60
        last_tick_time = pygame.time.get_ticks()
        
        save_state()

    def save_state():
        state = {
            'board': copy.deepcopy(board),
            'turn': turn,
            'last_move': last_move,
            'has_moved': copy.deepcopy(has_moved),
            'white_captured_pieces': copy.deepcopy(white_captured_pieces),
            'black_captured_pieces': copy.deepcopy(black_captured_pieces),
            'move_log': copy.deepcopy(move_log),
            'white_time_left': white_time_left,
            'black_time_left': black_time_left,
            'game_mode': game_mode,
            'ai_depth': ai_depth
        }
        game_history.append(state)

    def undo_move():
        nonlocal board, turn, last_move, has_moved, white_captured_pieces, black_captured_pieces, move_log, white_time_left, black_time_left
        if len(game_history) > 1:
            game_history.pop()
            state = game_history[-1]
            board[:] = state['board'][:]
            turn = state['turn']
            last_move = state['last_move']
            has_moved.clear()
            has_moved.update(state['has_moved'])
            white_captured_pieces[:] = state['white_captured_pieces'][:]
            black_captured_pieces[:] = state['black_captured_pieces'][:]
            move_log[:] = state['move_log'][:]
            white_time_left = state['white_time_left']
            black_time_left = state['black_time_left']
            print("Langkah dibatalkan.")
        else:
            print("Tidak ada lagi langkah yang bisa dibatalkan.")
    
    def save_game_to_file():
        state_to_save = {
            'board': game_history[-1]['board'],
            'turn': game_history[-1]['turn'],
            'last_move': game_history[-1]['last_move'],
            'has_moved': game_history[-1]['has_moved'],
            'white_captured_pieces': game_history[-1]['white_captured_pieces'],
            'black_captured_pieces': game_history[-1]['black_captured_pieces'],
            'move_log': game_history[-1]['move_log'],
            'white_time_left': game_history[-1]['white_time_left'],
            'black_time_left': game_history[-1]['black_time_left'],
            'game_mode': game_mode,
            'ai_depth': ai_depth
        }
        try:
            with open('savegame.json', 'w') as f:
                json.dump(state_to_save, f, indent=4)
            print("Permainan berhasil disimpan!")
            return True
        except IOError as e:
            print(f"Error: Gagal menyimpan permainan: {e}")
            return False

    def load_game_from_file():
        nonlocal board, turn, last_move, has_moved, white_captured_pieces, black_captured_pieces, move_log, game_history, game_mode, ai_depth, white_time_left, black_time_left, last_tick_time
        try:
            with open('savegame.json', 'r') as f:
                state_loaded = json.load(f)
            
            board[:] = state_loaded['board'][:]
            turn = state_loaded['turn']
            last_move = tuple(state_loaded['last_move']) if state_loaded['last_move'] else None
            has_moved.clear()
            has_moved.update(state_loaded['has_moved'])
            white_captured_pieces[:] = state_loaded['white_captured_pieces'][:]
            black_captured_pieces[:] = state_loaded['black_captured_pieces'][:]
            move_log[:] = state_loaded['move_log'][:]
            white_time_left = state_loaded['white_time_left']
            black_time_left = state_loaded['black_time_left']
            game_mode = state_loaded['game_mode']
            ai_depth = state_loaded['ai_depth']
            
            game_history.clear()
            game_history.append(state_loaded)
            last_tick_time = pygame.time.get_ticks()
            
            print("Permainan berhasil dimuat!")
            return True
        except (IOError, KeyError) as e:
            print(f"Error: Gagal memuat permainan: {e}")
            return False
            
    load_pieces()
    load_sounds()
    
    is_animating = False
    animation_data = {}
    
    while run:
        clock.tick(60)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()

                if game_state == "MENU":
                    vs_ai_rect, vs_player_rect, quit_rect, difficulty_buttons, load_game_rect = draw_menu(WIN, ai_depth)
                    if vs_ai_rect.collidepoint(pos):
                        game_state = "PLAYING"
                        reset_game("VS_AI", ai_depth)
                        print("Memulai permainan vs. AI!")
                    elif vs_player_rect.collidepoint(pos):
                        game_state = "PLAYING"
                        reset_game("2_PLAYER", 0)
                        print("Memulai permainan 2-Pemain!")
                    elif quit_rect.collidepoint(pos):
                        run = False
                    elif load_game_rect.collidepoint(pos):
                        if os.path.exists('savegame.json'):
                            if load_game_from_file():
                                game_state = "PLAYING"
                                print("Permainan dimuat. Lanjutkan bermain.")
                            else:
                                print("Tidak ada file permainan yang tersimpan.")
                        else:
                            print("Tidak ada file permainan yang tersimpan.")
                    
                    for text, (depth, rect) in difficulty_buttons.items():
                        if rect.collidepoint(pos):
                            ai_depth = depth
                            print(f"Tingkat kesulitan AI diubah menjadi: {text}")

                elif game_state == "GAME_OVER":
                    return_to_menu_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 50, 200, 50)
                    if return_to_menu_rect.collidepoint(pos):
                        game_state = "MENU"
                
                elif game_state == "PLAYING" and not is_animating:
                    if pawn_promotion:
                        promotion_rects = draw_promotion_choices_ui(WIN, turn, promotion_pos)
                        for i, rect in enumerate(promotion_rects):
                            if rect.collidepoint(pos):
                                pieces = ['Q', 'R', 'B', 'N'] if turn == 'white' else ['q', 'r', 'b', 'n']
                                piece_type = pieces[i]
                                promo_row, promo_col = promotion_pos
                                board[promo_row][promo_col] = piece_type
                                pawn_promotion = False
                                turn = 'black' if turn == 'white' else 'white'
                                last_move = (promotion_pos, promotion_pos)
                                if game_mode == "VS_AI": ai_turn_start_time = pygame.time.get_ticks() if turn == 'black' else None
                                SOUNDS['move'].play()
                                move_log.clear()  # Hapus log lama
                                move_log.append(f"Promosi ke {piece_type} di ({promo_row}, {promo_col})") # Tambahkan baris baru
                                save_state()
                                break
                        continue
                        
                    col = pos[0] // SQUARE_SIZE
                    row = pos[1] // SQUARE_SIZE
                    
                    in_game_buttons = draw_in_game_buttons(WIN)
                    if in_game_buttons['undo'].collidepoint(pos):
                        undo_move()
                        continue
                    elif in_game_buttons['save'].collidepoint(pos):
                        save_game_to_file()
                        continue
                    elif in_game_buttons['resign'].collidepoint(pos):
                        winner_is = 'black' if turn == 'white' else 'white'
                        game_state = 'GAME_OVER'
                        game_over = f"{winner_is}_resigned"
                        continue
                    
                    if col >= 8: continue
                    
                    if turn == 'white' or (turn == 'black' and game_mode == '2_PLAYER'):
                        piece_at_click = board[row][col]
                        is_white_piece = piece_at_click.isupper()
                        is_correct_turn = (turn == 'white' and is_white_piece) or (turn == 'black' and not is_white_piece)
                        
                        if selected_piece is None:
                            if piece_at_click != " " and is_correct_turn:
                                selected_piece = (row, col)
                        else:
                            old_row, old_col = selected_piece
                            new_row, new_col = row, col
                            piece_to_move = board[old_row][old_col]
                            
                            if (old_row, old_col) == (new_row, new_col):
                                selected_piece = None
                                continue
                            
                            if is_valid_move(board, piece_to_move, (old_row, old_col), (new_row, new_col), last_move, has_moved):
                                is_capture = board[new_row][new_col] != " "
                                captured_piece = board[new_row][new_col]
                                
                                is_animating = True
                                animation_data = {
                                    'piece': piece_to_move,
                                    'old_pos': selected_piece,
                                    'new_pos': (new_row, new_col),
                                    'start_time': pygame.time.get_ticks(),
                                    'is_capture': is_capture,
                                    'captured_piece': captured_piece
                                }
                                board[old_row][old_col] = " "
                                selected_piece = None

        if game_state == "PLAYING":
            current_time = pygame.time.get_ticks()
            elapsed_time_ms = current_time - last_tick_time
            last_tick_time = current_time
            
            if turn == 'white':
                white_time_left -= elapsed_time_ms / 1000
            else:
                black_time_left -= elapsed_time_ms / 1000
            
            if not is_animating and not pawn_promotion and turn == 'black' and game_mode == "VS_AI" and ai_turn_start_time is not None and (pygame.time.get_ticks() - ai_turn_start_time) > AI_DELAY_MS:
                ai_move_result = ai_move(board, 'black', last_move, has_moved, white_time_left, black_time_left, ai_depth)
                if ai_move_result:
                    old_pos, new_pos = ai_move_result
                    piece_to_move = board[old_pos[0]][old_pos[1]]
                    is_capture = board[new_pos[0]][new_pos[1]] != " "
                    captured_piece = board[new_pos[0]][new_pos[1]]
                    
                    is_animating = True
                    animation_data = {
                        'piece': piece_to_move,
                        'old_pos': old_pos,
                        'new_pos': new_pos,
                        'start_time': pygame.time.get_ticks(),
                        'is_capture': is_capture,
                        'captured_piece': captured_piece
                    }
                    board[old_pos[0]][old_pos[1]] = " "

            WIN.fill((0,0,0))
            draw_board(WIN)
            
            if last_move:
                old_pos, new_pos = last_move
                pygame.draw.rect(WIN, LAST_MOVE_COLOR, (old_pos[1] * SQUARE_SIZE, old_pos[0] * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
                pygame.draw.rect(WIN, LAST_MOVE_COLOR, (new_pos[1] * SQUARE_SIZE, new_pos[0] * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
            
            if selected_piece:
                row, col = selected_piece
                pygame.draw.rect(WIN, HIGHLIGHT_COLOR, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE), 3)

            if is_animating:
                elapsed_time = pygame.time.get_ticks() - animation_data['start_time']
                progress = min(elapsed_time / ANIMATION_DURATION_MS, 1.0)
                
                old_pos = animation_data['old_pos']
                new_pos = animation_data['new_pos']
                
                start_x, start_y = old_pos[1] * SQUARE_SIZE, old_pos[0] * SQUARE_SIZE
                end_x, end_y = new_pos[1] * SQUARE_SIZE, new_pos[0] * SQUARE_SIZE
                
                current_x = start_x + (end_x - start_x) * progress
                current_y = start_y + (end_y - start_y) * progress
                
                draw_pieces(WIN, board, animating_piece_data=animation_data)
                
                WIN.blit(PIECES[animation_data['piece']], (current_x, current_y))

                if progress >= 1.0:
                    is_animating = False
                    
                    piece_to_move = animation_data['piece']
                    is_capture = animation_data['is_capture']
                    captured_piece = animation_data['captured_piece']
                    old_pos = animation_data['old_pos']
                    new_pos = animation_data['new_pos']
                    
                    if is_capture or (piece_to_move.lower() == 'p' and old_pos[1] != new_pos[1] and board[old_pos[0]][new_pos[1]] != " "):
                        if piece_to_move.isupper(): black_captured_pieces.append(captured_piece)
                        else: white_captured_pieces.append(captured_piece)
                    
                    is_en_passant = piece_to_move.lower() == 'p' and old_pos[1] != new_pos[1] and board[new_pos[0]][new_pos[1]] == " "
                    if is_en_passant:
                        if piece_to_move.isupper(): black_captured_pieces.append(board[old_pos[0]][new_pos[1]])
                        else: white_captured_pieces.append(board[old_pos[0]][new_pos[1]])
                        board[old_pos[0]][new_pos[1]] = " "
                    
                    is_castling = piece_to_move.lower() == 'k' and abs(new_pos[1] - old_pos[1]) == 2
                    if is_castling:
                        if new_pos[1] == 6:
                            rook_piece = board[old_pos[0]][7]
                            board[old_pos[0]][5] = rook_piece
                            board[old_pos[0]][7] = " "
                        else:
                            rook_piece = board[old_pos[0]][0]
                            board[old_pos[0]][3] = rook_piece
                            board[old_pos[0]][0] = " "
                    
                    board[new_pos[0]][new_pos[1]] = piece_to_move
                    
                    if is_capture or is_en_passant: SOUNDS['capture'].play()
                    else: SOUNDS['move'].play()
                    
                    # --- PERBAIKAN LOG GERAKAN DIMULAI DI SINI ---
                    # Hapus baris log lama dan tambahkan yang baru
                    move_log.clear() 
                    move_log.append(f"Gerakan: {piece_to_move} ({old_pos[0]}, {old_pos[1]}) -> ({new_pos[0]}, {new_pos[1]})")
                    # --- PERBAIKAN LOG GERAKAN BERAKHIR DI SINI ---

                    if piece_to_move.lower() == 'p' and (new_pos[0] == 0 or new_pos[0] == 7):
                        pawn_promotion = True
                        promotion_pos = new_pos
                    else:
                        turn = 'black' if piece_to_move.isupper() else 'white'
                        if game_mode == "VS_AI": ai_turn_start_time = pygame.time.get_ticks() if turn == 'black' else None
                        save_state()

                    last_move = (old_pos, new_pos)
            else:
                draw_pieces(WIN, board)

            ai_is_thinking = (turn == 'black' and game_mode == "VS_AI" and ai_turn_start_time is not None)
            draw_panel_ui(WIN, turn, white_captured_pieces, black_captured_pieces, white_time_left, black_time_left, ai_is_thinking)
            draw_move_log(WIN, move_log)
            in_game_buttons = draw_in_game_buttons(WIN)
            
            winner = check_game_over(board, turn, last_move, has_moved, white_time_left, black_time_left)
            if winner:
                game_over = winner
                game_state = "GAME_OVER"
                pygame.time.wait(1000)
                
            if is_in_check(board, turn):
                if not is_check_sound_played:
                    SOUNDS['check'].play()
                    is_check_sound_played = True
                text = CHECK_FONT.render(f"Giliran {turn.upper()} dalam posisi SEKAK!", True, (255, 0, 0))
                text_rect = text.get_rect(center=(300, HEIGHT - 50))
                WIN.blit(text, text_rect)
        
        elif game_state == "MENU":
            draw_menu(WIN, ai_depth)
            
        elif game_state == "GAME_OVER":
            draw_board(WIN)
            draw_pieces(WIN, board)
            draw_panel_ui(WIN, turn, white_captured_pieces, black_captured_pieces, white_time_left, black_time_left, False)
            draw_move_log(WIN, move_log)
            return_to_menu_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 50, 200, 50)
            draw_game_over(WIN, game_over, return_to_menu_rect)
        
        pygame.display.update()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()