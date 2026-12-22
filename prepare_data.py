import csv
import os
from pathlib import Path
import chess
import numpy as np

ROOT = Path(__file__).resolve().parent

# Map each piece type + color to a layer (0 to 11)
PIECE_TO_LAYER = {
    (chess.PAWN, chess.WHITE): 0,
    (chess.KNIGHT, chess.WHITE): 1,
    (chess.BISHOP, chess.WHITE): 2,
    (chess.ROOK, chess.WHITE): 3,
    (chess.QUEEN, chess.WHITE): 4,
    (chess.KING, chess.WHITE): 5,
    (chess.PAWN, chess.BLACK): 6,
    (chess.KNIGHT, chess.BLACK): 7,
    (chess.BISHOP, chess.BLACK): 8,
    (chess.ROOK, chess.BLACK): 9,
    (chess.QUEEN, chess.BLACK): 10,
    (chess.KING, chess.BLACK): 11,
}

WINNER_TO_SCORE = {
    "white": 1.0,
    "black": -1.0,
    "draw": 0.0,
}


def encode_board(board):
    # 12 layers x 64 squares = 768 numbers, plus 1 number for turn = 769
    vec = np.zeros(769, dtype=np.float32)

    for square, piece in board.piece_map().items():
        layer = PIECE_TO_LAYER[(piece.piece_type, piece.color)]
        row = 7 - chess.square_rank(square)
        col = chess.square_file(square)
        vec[layer * 64 + row * 8 + col] = 1.0

    vec[768] = 1.0 if board.turn == chess.WHITE else 0.0
    return vec


def main():
    if not (ROOT / "games.csv").exists():
        print("games.csv not found in", ROOT)
        print("Download it from https://www.kaggle.com/datasets/datasnaek/chess and place games.csv here.")
        return

    X = []
    y = []

    with open(ROOT / "games.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for game_num, row in enumerate(reader):
            if game_num >= 2000:  # start with 2,000 games so it runs fast
                break

            winner = row["winner"]
            if winner not in WINNER_TO_SCORE:
                continue
            score = WINNER_TO_SCORE[winner]

            board = chess.Board()
            for move_num, move_san in enumerate(row["moves"].split()):
                board.push_san(move_san)
                if move_num >= 4:  # skip first few opening moves
                    X.append(encode_board(board))
                    y.append(score)

    X = np.array(X, dtype=np.float32)
    y = np.array(y, dtype=np.float32)

    np.savez_compressed(ROOT / "dataset.npz", X=X, y=y)
    print("Saved", len(X), "positions to dataset.npz")


if __name__ == "__main__":
    main()
