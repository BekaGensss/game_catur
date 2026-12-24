"""Unit tests for Catur Klasik chess_engine rules and AI."""

import unittest

from chess_engine import (
    DIFFICULTY_EASY,
    ai_move,
    apply_move_sim,
    check_game_over,
    compute_material_advantage,
    format_move_san,
    get_all_legal_moves,
    get_legal_moves_for_piece,
    initial_board,
    initial_has_moved,
    is_in_check,
    is_valid_move,
)


class TestChessEngine(unittest.TestCase):
    def test_initial_legal_moves_count(self):
        board = initial_board()
        hm = initial_has_moved()
        moves = get_all_legal_moves(board, "white", None, hm)
        self.assertEqual(len(moves), 20)

    def test_pawn_double_push_and_en_passant(self):
        board = initial_board()
        hm = initial_has_moved()
        # 1. e4
        board, hm, lm = apply_move_sim(board, ((6, 4), (4, 4)), hm)
        # 1... a6
        board, hm, lm = apply_move_sim(board, ((1, 0), (2, 0)), hm)
        # 2. e5
        board, hm, lm = apply_move_sim(board, ((4, 4), (3, 4)), hm)
        # 2... d5 (double push)
        board, hm, lm = apply_move_sim(board, ((1, 3), (3, 3)), hm)
        # White pawn on e5 can capture en passant on d6 (2, 3)
        self.assertTrue(is_valid_move(board, "P", (3, 4), (2, 3), lm, hm))

    def test_castling_kingside(self):
        board = [[" " for _ in range(8)] for _ in range(8)]
        board[7][4] = "K"
        board[7][7] = "R"
        board[0][4] = "k"
        hm = initial_has_moved()
        legal = get_legal_moves_for_piece(board, (7, 4), None, hm)
        self.assertIn((7, 6), legal)

        new_board, new_hm, _ = apply_move_sim(board, ((7, 4), (7, 6)), hm)
        self.assertEqual(new_board[7][6], "K")
        self.assertEqual(new_board[7][5], "R")
        self.assertTrue(new_hm["white_king"])

    def test_fools_mate_detection_and_san(self):
        board = initial_board()
        hm = initial_has_moved()
        # 1. f3 e5 2. g4 Qh4#
        board, hm, lm = apply_move_sim(board, ((6, 5), (5, 5)), hm)
        board, hm, lm = apply_move_sim(board, ((1, 4), (3, 4)), hm)
        board, hm, lm = apply_move_sim(board, ((6, 6), (4, 6)), hm)
        before = [r[:] for r in board]
        board, hm, lm = apply_move_sim(board, ((0, 3), (4, 7)), hm)

        self.assertTrue(is_in_check(board, "white"))
        self.assertEqual(check_game_over(board, "white", lm, hm, 600, 600), "black")
        san = format_move_san(before, ((0, 3), (4, 7)), False, False, False, None, board, "white", lm, hm)
        self.assertEqual(san, "Qh4#")

    def test_material_advantage(self):
        board = initial_board()
        board[0][3] = " "  # Remove black queen
        w_adv, b_adv = compute_material_advantage(board)
        self.assertEqual((w_adv, b_adv), (9, 0))

    def test_ai_returns_legal_move(self):
        board = initial_board()
        hm = initial_has_moved()
        board, hm, lm = apply_move_sim(board, ((6, 4), (4, 4)), hm)
        mv = ai_move(board, "black", lm, hm, DIFFICULTY_EASY)
        self.assertIsNotNone(mv)
        legal = get_all_legal_moves(board, "black", lm, hm)
        self.assertIn(mv, legal)


if __name__ == "__main__":
    unittest.main()
