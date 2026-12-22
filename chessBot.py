from pathlib import Path
import json

import joblib
import numpy as np
from model_paths import resolve_model

LAYERS = {"wp": 0, "wN": 1, "wB": 2, "wR": 3, "wQ": 4, "wK": 5,
          "bp": 6, "bN": 7, "bB": 8, "bR": 9, "bQ": 10, "bK": 11}
MODEL_PATH = Path(__file__).with_name('champion.joblib')
_model = None


def encode_state(gs):
    vec = np.zeros(769, dtype=np.float32)
    for r, row in enumerate(gs.board):
        for c, piece in enumerate(row):
            if piece != '--':
                vec[LAYERS[piece] * 64 + r * 8 + c] = 1
    vec[768] = float(gs.whiteToMove)
    return vec


def evaluate_board(gs):
    global _model
    if _model is None:
        state_path = MODEL_PATH.parent / 'generations' / 'state.json'
        path = MODEL_PATH
        if state_path.exists():
            state = json.loads(state_path.read_text(encoding='utf-8'))
            path = resolve_model(state['champion'])
        _model = joblib.load(path)
    return float(_model.predict(encode_state(gs).reshape(1, -1))[0])


def ordered_moves(gs, moves):
    values = {"p": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 0, "-": 0}
    expanded = []
    for start, end in moves:
        piece = gs.board[start[0]][start[1]]
        if piece[1] == "p" and end[0] in (0, 7):
            expanded.extend((start, end, promotion) for promotion in ("Q", "R", "B", "N"))
        else:
            expanded.append((start, end))
    return sorted(expanded, key=lambda m: (
        len(m) == 3, values[gs.board[m[1][0]][m[1][1]][1]]
    ), reverse=True)


def search(gs, depth, alpha, beta, ply):
    moves = gs.getValidMoves()
    if not moves:
        if gs.inCheck():
            return (-100000 + ply) if gs.whiteToMove else (100000 - ply)
        return 0.0
    if gs.drawReason():
        return 0.0
    if depth == 0:
        return evaluate_board(gs)
    white = gs.whiteToMove
    best = float("-inf") if white else float("inf")
    for move in ordered_moves(gs, moves):
        gs.makeMove(*move)
        try:
            score = search(gs, depth - 1, alpha, beta, ply + 1)
        finally:
            gs.undoMove()
        if white:
            best = max(best, score)
            alpha = max(alpha, best)
        else:
            best = min(best, score)
            beta = min(beta, best)
        if alpha >= beta:
            break
    return best


def find_best_move(gs, depth=2):
    if depth < 1:
        raise ValueError("Search depth must be at least one")
    moves = gs.getValidMoves()
    if not moves or gs.drawReason():
        return None
    white = gs.whiteToMove
    best_score = float("-inf") if white else float("inf")
    best_move = None
    alpha, beta = float("-inf"), float("inf")
    for move in ordered_moves(gs, moves):
        gs.makeMove(*move)
        try:
            score = search(gs, depth - 1, alpha, beta, 1)
        finally:
            gs.undoMove()
        if (white and score > best_score) or (not white and score < best_score):
            best_score, best_move = score, move
        if white:
            alpha = max(alpha, best_score)
        else:
            beta = min(beta, best_score)
    return best_move
