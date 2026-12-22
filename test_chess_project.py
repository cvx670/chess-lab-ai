import random
import unittest

import chess
import chessBot
from chessEngine import GameState
from generationLoop import play_game, promotion_test


def from_fen(fen):
    board = chess.Board(fen)
    gs = GameState()
    gs.board = [["--"] * 8 for _ in range(8)]
    names = {chess.PAWN: "p", chess.KNIGHT: "N", chess.BISHOP: "B",
             chess.ROOK: "R", chess.QUEEN: "Q", chess.KING: "K"}
    for square, piece in board.piece_map().items():
        gs.board[7 - chess.square_rank(square)][chess.square_file(square)] = (
            ("w" if piece.color else "b") + names[piece.piece_type])
    gs.whiteToMove = board.turn
    def loc(square):
        return 7 - chess.square_rank(square), chess.square_file(square)
    gs.whiteKingLocation = loc(board.king(chess.WHITE))
    gs.blackKingLocation = loc(board.king(chess.BLACK))
    gs.castleRights = [board.has_kingside_castling_rights(chess.WHITE),
                       board.has_queenside_castling_rights(chess.WHITE),
                       board.has_kingside_castling_rights(chess.BLACK),
                       board.has_queenside_castling_rights(chess.BLACK)]
    gs.castleRightsLog = [gs.castleRights[:]]
    gs.halfmoveClock = board.halfmove_clock
    gs.halfmoveLog = [gs.halfmoveClock]
    gs.positionLog = [gs.positionKey()]
    return gs


class RulesTests(unittest.TestCase):
    def test_castle_through_pawn_attack(self):
        gs = from_fen("k7/8/8/8/8/8/4p3/4K2R w K - 0 1")
        self.assertNotIn(((7, 4), (7, 6)), gs.getValidMoves())

    def test_underpromotion_and_undo(self):
        gs = from_fen("7k/P7/8/8/8/8/8/7K w - - 0 1")
        before = gs.positionKey()
        gs.makeMove((1, 0), (0, 0), "N")
        self.assertEqual(gs.board[0][0], "wN")
        gs.undoMove()
        self.assertEqual(gs.positionKey(), before)

    def test_repetition_and_undo(self):
        gs = GameState()
        cycle = [((7, 6), (5, 5)), ((0, 6), (2, 5)),
                 ((5, 5), (7, 6)), ((2, 5), (0, 6))]
        for move in cycle * 2:
            gs.makeMove(*move)
        self.assertEqual(gs.drawReason(), "Threefold repetition")
        gs.undoMove()
        self.assertIsNone(gs.drawReason())

    def test_fifty_move_clock(self):
        gs = from_fen("7k/8/8/8/8/8/R7/7K w - - 99 1")
        gs.makeMove((6, 0), (6, 1))
        self.assertEqual(gs.drawReason(), "Fifty-move rule")
        gs.undoMove()
        self.assertEqual(gs.halfmoveClock, 99)

    def test_search_restores_state(self):
        gs = GameState()
        before = gs.positionKey()
        move = chessBot.find_best_move(gs)
        self.assertIn(move[:2], gs.getValidMoves())
        self.assertEqual(gs.positionKey(), before)
        self.assertEqual(len(gs.positionLog), 1)

    def test_unfinished_and_promotion_test(self):
        result, _ = play_game(None, None, random.Random(1), 2, epsilon=1)
        self.assertIsNone(result)
        self.assertFalse(promotion_test([1, 1], .55, 8)[0])
        self.assertTrue(promotion_test([1] * 8, .55, 8)[0])


if __name__ == "__main__":
    unittest.main()
