"""Chess rules, algebraic notation, evaluation, and alpha-beta AI engine."""

import copy
import random
import sys

DIFFICULTY_EASY = 1
DIFFICULTY_MEDIUM = 2
DIFFICULTY_HARD = 3

PIECE_VALUES = {'p': 100, 'n': 320, 'b': 330, 'r': 500, 'q': 900, 'k': 20000}
MATERIAL_POINTS = {'p': 1, 'n': 3, 'b': 3, 'r': 5, 'q': 9}

PAWN_PST = [
    [ 0,  0,  0,  0,  0,  0,  0,  0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [ 5,  5, 10, 25, 25, 10,  5,  5],
    [ 0,  0,  0, 20, 20,  0,  0,  0],
    [ 5, -5,-10,  0,  0,-10, -5,  5],
    [ 5, 10, 10,-20,-20, 10, 10,  5],
    [ 0,  0,  0,  0,  0,  0,  0,  0],
]

KNIGHT_PST = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20,  0,  0,  0,  0,-20,-40],
    [-30,  0, 10, 15, 15, 10,  0,-30],
    [-30,  5, 15, 20, 20, 15,  5,-30],
    [-30,  0, 15, 20, 20, 15,  0,-30],
    [-30,  5, 10, 15, 15, 10,  5,-30],
    [-40,-20,  0,  5,  5,  0,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50],
]

BISHOP_PST = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5, 10, 10,  5,  0,-10],
    [-10,  5,  5, 10, 10,  5,  5,-10],
    [-10,  0, 10, 10, 10, 10,  0,-10],
    [-10, 10, 10, 10, 10, 10, 10,-10],
    [-10,  5,  0,  0,  0,  0,  5,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20],
]

ROOK_PST = [
    [ 0,  0,  0,  0,  0,  0,  0,  0],
    [ 5, 10, 10, 10, 10, 10, 10,  5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [ 0,  0,  0,  5,  5,  0,  0,  0],
]

QUEEN_PST = [
    [-20,-10,-10, -5, -5,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5,  5,  5,  5,  0,-10],
    [-5,  0,  5,  5,  5,  5,  0, -5],
    [ 0,  0,  5,  5,  5,  5,  0, -5],
    [-10,  5,  5,  5,  5,  5,  0,-10],
    [-10,  0,  5,  0,  0,  0,  0,-10],
    [-20,-10,-10, -5, -5,-10,-10,-20],
]

KING_PST = [
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-20,-30,-30,-40,-40,-30,-30,-20],
    [-10,-20,-20,-20,-20,-20,-20,-10],
    [ 20, 20,  0,  0,  0,  0, 20, 20],
    [ 20, 30, 10,  0,  0, 10, 30, 20],
]

PST_MAP = {
    'p': PAWN_PST,
    'n': KNIGHT_PST,
    'b': BISHOP_PST,
    'r': ROOK_PST,
    'q': QUEEN_PST,
    'k': KING_PST,
}


def initial_board():
    return [
        ["r", "n", "b", "q", "k", "b", "n", "r"],
        ["p", "p", "p", "p", "p", "p", "p", "p"],
        [" ", " ", " ", " ", " ", " ", " ", " "],
        [" ", " ", " ", " ", " ", " ", " ", " "],
        [" ", " ", " ", " ", " ", " ", " ", " "],
        [" ", " ", " ", " ", " ", " ", " ", " "],
        ["P", "P", "P", "P", "P", "P", "P", "P"],
        ["R", "N", "B", "Q", "K", "B", "N", "R"],
    ]


def initial_has_moved():
    return {
        'white_king': False,
        'black_king': False,
        'white_rook_a': False,
        'white_rook_h': False,
        'black_rook_a': False,
        'black_rook_h': False,
    }


def pos_to_alg(pos):
    r, c = pos
    return f"{chr(ord('a') + c)}{8 - r}"


def is_path_blocked(board, old_pos, new_pos):
    old_row, old_col = old_pos
    new_row, new_col = new_pos
    dr = new_row - old_row
    dc = new_col - old_col

    if dr != 0 and dc != 0 and abs(dr) != abs(dc):
        return False

    step_r = (1 if dr > 0 else -1) if dr != 0 else 0
    step_c = (1 if dc > 0 else -1) if dc != 0 else 0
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


def is_valid_move_without_check(board, piece, old_pos, new_pos, last_move):
    old_row, old_col = old_pos
    new_row, new_col = new_pos

    if not (0 <= new_row < 8 and 0 <= new_col < 8):
        return False
    if old_pos == new_pos:
        return False

    target_piece = board[new_row][new_col]
    is_white_piece = piece.isupper()
    if target_piece != " " and is_white_piece == target_piece.isupper():
        return False

    piece_type = piece.lower()
    if piece_type == 'p':
        if is_white_piece:
            if new_col == old_col and target_piece == " ":
                if new_row == old_row - 1:
                    return True
                if old_row == 6 and new_row == 4 and board[5][old_col] == " ":
                    return True
            if abs(new_col - old_col) == 1 and new_row == old_row - 1:
                if target_piece != " " and target_piece.islower():
                    return True
                if target_piece == " " and last_move:
                    adj = board[old_row][new_col]
                    if adj == 'p' and last_move[0] == (old_row - 2, new_col) and last_move[1] == (old_row, new_col):
                        return True
        else:
            if new_col == old_col and target_piece == " ":
                if new_row == old_row + 1:
                    return True
                if old_row == 1 and new_row == 3 and board[2][old_col] == " ":
                    return True
            if abs(new_col - old_col) == 1 and new_row == old_row + 1:
                if target_piece != " " and target_piece.isupper():
                    return True
                if target_piece == " " and last_move:
                    adj = board[old_row][new_col]
                    if adj == 'P' and last_move[0] == (old_row + 2, new_col) and last_move[1] == (old_row, new_col):
                        return True
    elif piece_type == 'r':
        return (old_row == new_row or old_col == new_col) and not is_path_blocked(board, old_pos, new_pos)
    elif piece_type == 'n':
        dr = abs(old_row - new_row)
        dc = abs(old_col - new_col)
        return (dr == 2 and dc == 1) or (dr == 1 and dc == 2)
    elif piece_type == 'b':
        return abs(old_row - new_row) == abs(old_col - new_col) and not is_path_blocked(board, old_pos, new_pos)
    elif piece_type == 'q':
        return (old_row == new_row or old_col == new_col or abs(old_row - new_row) == abs(old_col - new_col)) and not is_path_blocked(board, old_pos, new_pos)
    elif piece_type == 'k':
        return abs(old_row - new_row) <= 1 and abs(old_col - new_col) <= 1
    return False


def is_in_check(board, turn):
    king_pos = find_king(board, turn)
    if not king_pos:
        return False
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


def is_castling_possible(board, piece, old_pos, new_pos, has_moved_data):
    old_row, old_col = old_pos
    new_row, new_col = new_pos
    is_white = piece.isupper()

    if piece.lower() != 'k' or abs(new_col - old_col) != 2 or new_row != old_row:
        return False

    if is_white:
        if has_moved_data['white_king'] or is_in_check(board, 'white'):
            return False
        if new_col == 6:
            if has_moved_data['white_rook_h'] or board[old_row][7] != 'R':
                return False
            if is_path_blocked(board, old_pos, (old_row, 7)) or is_square_attacked(board, (old_row, 5), 'white') or is_square_attacked(board, (old_row, 6), 'white'):
                return False
            return True
        elif new_col == 2:
            if has_moved_data['white_rook_a'] or board[old_row][0] != 'R':
                return False
            if is_path_blocked(board, old_pos, (old_row, 0)) or board[old_row][1] != " " or is_square_attacked(board, (old_row, 3), 'white') or is_square_attacked(board, (old_row, 2), 'white'):
                return False
            return True
    else:
        if has_moved_data['black_king'] or is_in_check(board, 'black'):
            return False
        if new_col == 6:
            if has_moved_data['black_rook_h'] or board[old_row][7] != 'r':
                return False
            if is_path_blocked(board, old_pos, (old_row, 7)) or is_square_attacked(board, (old_row, 5), 'black') or is_square_attacked(board, (old_row, 6), 'black'):
                return False
            return True
        elif new_col == 2:
            if has_moved_data['black_rook_a'] or board[old_row][0] != 'r':
                return False
            if is_path_blocked(board, old_pos, (old_row, 0)) or board[old_row][1] != " " or is_square_attacked(board, (old_row, 3), 'black') or is_square_attacked(board, (old_row, 2), 'black'):
                return False
            return True
    return False


def is_valid_move(board, piece, old_pos, new_pos, last_move, has_moved_data):
    if not is_valid_move_without_check(board, piece, old_pos, new_pos, last_move):
        if not (piece.lower() == 'k' and is_castling_possible(board, piece, old_pos, new_pos, has_moved_data)):
            return False

    temp_board = [row[:] for row in board]
    temp_piece = temp_board[old_pos[0]][old_pos[1]]

    is_en_passant = temp_piece.lower() == 'p' and old_pos[1] != new_pos[1] and board[new_pos[0]][new_pos[1]] == " "
    if is_en_passant:
        temp_board[old_pos[0]][new_pos[1]] = " "

    temp_board[new_pos[0]][new_pos[1]] = temp_piece
    temp_board[old_pos[0]][old_pos[1]] = " "

    if temp_piece.lower() == 'k' and abs(new_pos[1] - old_pos[1]) == 2:
        if new_pos[1] == 6:
            temp_board[new_pos[0]][5] = temp_board[new_pos[0]][7]
            temp_board[new_pos[0]][7] = " "
        else:
            temp_board[new_pos[0]][3] = temp_board[new_pos[0]][0]
            temp_board[new_pos[0]][0] = " "

    return not is_in_check(temp_board, 'white' if piece.isupper() else 'black')


def get_legal_moves_for_piece(board, pos, last_move, has_moved_data):
    r, c = pos
    piece = board[r][c]
    if piece == " ":
        return []
    moves = []
    for nr in range(8):
        for nc in range(8):
            if is_valid_move(board, piece, pos, (nr, nc), last_move, has_moved_data):
                moves.append((nr, nc))
    return moves


def get_all_legal_moves(board, turn, last_move, has_moved_data):
    legal_moves = []
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != " " and ((turn == 'white' and piece.isupper()) or (turn == 'black' and piece.islower())):
                for nr in range(8):
                    for nc in range(8):
                        if is_valid_move(board, piece, (r, c), (nr, nc), last_move, has_moved_data):
                            legal_moves.append(((r, c), (nr, nc)))
    return legal_moves


def apply_move_sim(board, move, has_moved_data, promotion_piece='q'):
    """Apply a move on a copied board and has_moved dict (used by AI & notation)."""
    old_pos, new_pos = move
    new_board = [row[:] for row in board]
    new_hm = has_moved_data.copy()

    piece = new_board[old_pos[0]][old_pos[1]]

    if piece == 'K':
        new_hm['white_king'] = True
    elif piece == 'k':
        new_hm['black_king'] = True
    elif piece == 'R':
        if old_pos == (7, 0):
            new_hm['white_rook_a'] = True
        elif old_pos == (7, 7):
            new_hm['white_rook_h'] = True
    elif piece == 'r':
        if old_pos == (0, 0):
            new_hm['black_rook_a'] = True
        elif old_pos == (0, 7):
            new_hm['black_rook_h'] = True

    is_en_passant = piece.lower() == 'p' and old_pos[1] != new_pos[1] and new_board[new_pos[0]][new_pos[1]] == " "
    if is_en_passant:
        new_board[old_pos[0]][new_pos[1]] = " "

    if piece.lower() == 'k' and abs(new_pos[1] - old_pos[1]) == 2:
        if new_pos[1] == 6:
            new_board[old_pos[0]][5] = new_board[old_pos[0]][7]
            new_board[old_pos[0]][7] = " "
        else:
            new_board[old_pos[0]][3] = new_board[old_pos[0]][0]
            new_board[old_pos[0]][0] = " "

    new_board[new_pos[0]][new_pos[1]] = piece
    new_board[old_pos[0]][old_pos[1]] = " "

    if piece == 'P' and new_pos[0] == 0:
        new_board[new_pos[0]][new_pos[1]] = promotion_piece.upper()
    elif piece == 'p' and new_pos[0] == 7:
        new_board[new_pos[0]][new_pos[1]] = promotion_piece.lower()

    new_last_move = move if piece.lower() == 'p' and abs(old_pos[0] - new_pos[0]) == 2 else None
    return new_board, new_hm, new_last_move


def format_move_san(board_before, move, is_capture, is_en_passant, is_castling, promotion_piece, board_after, next_turn, last_move_after, has_moved_after):
    """Format a move into standard algebraic notation (SAN)."""
    old_pos, new_pos = move
    piece = board_before[old_pos[0]][old_pos[1]]
    ptype = piece.lower()

    if is_castling:
        san = "O-O" if new_pos[1] == 6 else "O-O-O"
    else:
        dest = pos_to_alg(new_pos)
        captured = is_capture or is_en_passant
        if ptype == 'p':
            if captured:
                san = f"{chr(ord('a') + old_pos[1])}x{dest}"
            else:
                san = dest
            if promotion_piece:
                san += f"={promotion_piece.upper()}"
        else:
            cap_str = "x" if captured else ""
            san = f"{ptype.upper()}{cap_str}{dest}"

    if is_in_check(board_after, next_turn):
        if not get_all_legal_moves(board_after, next_turn, last_move_after, has_moved_after):
            san += "#"
        else:
            san += "+"

    return san


def compute_material_advantage(board):
    """Return (white_adv, black_adv) based on remaining material on board."""
    white_score = 0
    black_score = 0
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p == " " or p.lower() == 'k':
                continue
            pts = MATERIAL_POINTS.get(p.lower(), 0)
            if p.isupper():
                white_score += pts
            else:
                black_score += pts
    diff = white_score - black_score
    return (diff, 0) if diff > 0 else (0, -diff)


def evaluation_function(board):
    score = 0
    for row in range(8):
        for col in range(8):
            piece = board[row][col]
            if piece == " ":
                continue
            ptype = piece.lower()
            pst = PST_MAP[ptype]
            if piece.islower():
                score -= (PIECE_VALUES[ptype] + pst[7 - row][col])
            else:
                score += (PIECE_VALUES[ptype] + pst[row][col])
    return score


def _order_moves(board, moves):
    def score_move(m):
        _, (nr, nc) = m
        target = board[nr][nc]
        if target != " ":
            return 1000 + PIECE_VALUES.get(target.lower(), 0)
        return 0
    return sorted(moves, key=score_move, reverse=True)


def minimax(board, depth, alpha, beta, is_maximizing_player, last_move, has_moved_data):
    turn = 'white' if is_maximizing_player else 'black'
    all_moves = get_all_legal_moves(board, turn, last_move, has_moved_data)

    if not all_moves:
        if is_in_check(board, turn):
            return (-1000000 - depth) if is_maximizing_player else (1000000 + depth)
        return 0

    if depth == 0:
        return evaluation_function(board)

    ordered = _order_moves(board, all_moves)

    if is_maximizing_player:
        max_eval = -sys.maxsize
        for move in ordered:
            nb, nhm, nlm = apply_move_sim(board, move, has_moved_data, 'Q')
            ev = minimax(nb, depth - 1, alpha, beta, False, nlm, nhm)
            if ev > max_eval:
                max_eval = ev
            if ev > alpha:
                alpha = ev
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = sys.maxsize
        for move in ordered:
            nb, nhm, nlm = apply_move_sim(board, move, has_moved_data, 'q')
            ev = minimax(nb, depth - 1, alpha, beta, True, nlm, nhm)
            if ev < min_eval:
                min_eval = ev
            if ev < beta:
                beta = ev
            if beta <= alpha:
                break
        return min_eval


def ai_move(board, turn, last_move, has_moved_data, ai_depth):
    all_moves = get_all_legal_moves(board, turn, last_move, has_moved_data)
    if not all_moves:
        return None

    random.shuffle(all_moves)
    ordered = _order_moves(board, all_moves)
    is_max = (turn == 'white')
    best_move = ordered[0]
    best_eval = -sys.maxsize if is_max else sys.maxsize

    for move in ordered:
        nb, nhm, nlm = apply_move_sim(board, move, has_moved_data, 'Q' if is_max else 'q')
        ev = minimax(nb, ai_depth - 1, -sys.maxsize, sys.maxsize, not is_max, nlm, nhm)
        if is_max:
            if ev > best_eval:
                best_eval = ev
                best_move = move
        else:
            if ev < best_eval:
                best_eval = ev
                best_move = move
    return best_move


def check_game_over(board, turn, last_move, has_moved_data, white_time, black_time):
    if not find_king(board, 'white'):
        return 'black'
    if not find_king(board, 'black'):
        return 'white'

    if white_time is not None and white_time <= 0:
        return 'black_time'
    if black_time is not None and black_time <= 0:
        return 'white_time'

    legal_moves = get_all_legal_moves(board, turn, last_move, has_moved_data)
    if not legal_moves:
        if is_in_check(board, turn):
            return 'white' if turn == 'black' else 'black'
        return 'stalemate'
    return None
