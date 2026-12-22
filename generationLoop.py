"""Train chess model generations through self-play and paired tournaments."""
import argparse
import json
import math
import random
from pathlib import Path

import chess
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from prepare_data import encode_board
from model_paths import portable_path, resolve_model

ROOT = Path(__file__).resolve().parent
RUN = ROOT / "generations"
STATE = RUN / "state.json"


def save_state(state):
    temp = STATE.with_suffix(".tmp")
    temp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    temp.replace(STATE)


def choose_move(board, model, rng, epsilon=0.0):
    moves = list(board.legal_moves)
    if rng.random() < epsilon:
        return rng.choice(moves)
    positions = []
    scores = np.empty(len(moves), dtype=np.float32)
    indices = []
    for i, move in enumerate(moves):
        board.push(move)
        try:
            outcome = board.outcome()
            if outcome is not None:
                scores[i] = (0 if outcome.winner is None else
                             100 if outcome.winner == chess.WHITE else -100)
            else:
                positions.append(encode_board(board))
                indices.append(i)
        finally:
            board.pop()
    if positions:
        scores[indices] = model.predict(np.asarray(positions))
    best = scores.max() if board.turn == chess.WHITE else scores.min()
    return moves[int(rng.choice(np.flatnonzero(scores == best).tolist()))]


def play_game(white, black, rng, max_plies, epsilon=0.0, opening=()):
    board = chess.Board()
    for move in opening:
        board.push(move)
    positions = []
    def outcome_now():
        outcome = board.outcome()
        if outcome is not None:
            return outcome
        if board.halfmove_clock >= 100 or board.is_repetition(3):
            return chess.Outcome(chess.Termination.THREEFOLD_REPETITION, None)
        return None

    outcome = outcome_now()
    while outcome is None and board.ply() < max_plies:
        if epsilon > 0:
            positions.append(encode_board(board))
        model = white if board.turn == chess.WHITE else black
        board.push(choose_move(board, model, rng, epsilon))
        outcome = outcome_now()
    # None means unfinished and is excluded from training and match scoring.
    result = None if outcome is None else 0.0 if outcome.winner is None else (
        1.0 if outcome.winner == chess.WHITE else -1.0)
    return result, positions


def self_play(model, games, rng, max_plies, epsilon):
    X, y = [], []
    for i in range(games):
        result, positions = play_game(model, model, rng, max_plies, epsilon)
        if result is not None and positions:
            # Blend the final result with the previous model's estimate for
            # distant positions. This is a noisy bootstrap target.
            estimates = np.clip(model.predict(np.asarray(positions)), -1, 1)
            weights = 0.95 ** np.arange(len(positions), 0, -1)
            X.extend(positions)
            y.extend(weights * result + (1 - weights) * estimates)
        print(f"Self-play {i + 1}/{games}", flush=True)
    return np.asarray(X, dtype=np.float32), np.asarray(y, dtype=np.float32)


def tournament(candidate, champion, pairs, rng, max_plies):
    wins = losses = draws = 0
    pair_scores = []
    unfinished_pairs = 0
    for i in range(pairs):
        board = chess.Board()
        opening = []
        for _ in range(min(4, max_plies // 2)):
            if board.is_game_over():
                break
            move = rng.choice(list(board.legal_moves))
            opening.append(move)
            board.push(move)
        results = []
        for candidate_white in (True, False):
            white, black = ((candidate, champion) if candidate_white
                            else (champion, candidate))
            result, _ = play_game(white, black, rng, max_plies, opening=opening)
            results.append(None if result is None else result if candidate_white else -result)
        if any(value is None for value in results):
            unfinished_pairs += 1
        else:
            pair_scores.append(sum((value + 1) / 2 for value in results) / 2)
            for value in results:
                wins += value > 0
                losses += value < 0
                draws += value == 0
        print(f"Tournament pair {i + 1}/{pairs}", flush=True)
    return int(wins), int(losses), int(draws), pair_scores, unfinished_pairs


def promotion_test(pair_scores, threshold, min_pairs):
    if len(pair_scores) < min_pairs:
        return False, 1.0
    # One-sided exact sign test on paired opening scores, ignoring ties.
    positive = sum(s > 0.5 for s in pair_scores)
    negative = sum(s < 0.5 for s in pair_scores)
    n = positive + negative
    p = sum(math.comb(n, k) for k in range(positive, n + 1)) / (2 ** n) if n else 1.0
    return sum(pair_scores) / len(pair_scores) >= threshold and p <= 0.05, p


def numbered_files(pattern):
    return sorted(RUN.glob(pattern), key=lambda p: int(p.stem.rsplit("_", 1)[1]))


def trim_new_files(keep_data, keep_champions, champion_path):
    # Only manage files created by this version. Preserve all legacy files.
    for path in numbered_files("selfplay_v2_*.npz")[:-keep_data]:
        path.unlink()
    models = numbered_files("champion_v2_*.joblib")
    for path in models[:-keep_champions]:
        if path.resolve() != Path(champion_path).resolve():
            path.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generations", type=int, default=3,
                        help="Number of additional generations to attempt")
    parser.add_argument("--games", type=int, default=20)
    parser.add_argument("--pairs", type=int, default=10,
                        help="Tournament opening pairs (two games each)")
    parser.add_argument("--max-plies", type=int, default=160)
    parser.add_argument("--epsilon", type=float, default=0.10)
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--threshold", type=float, default=0.55)
    parser.add_argument("--min-pairs", type=int, default=8,
                        help="Minimum completed opening pairs for promotion")
    parser.add_argument("--keep-data", type=int, default=4,
                        help="Number of new-format self-play datasets to retain")
    parser.add_argument("--keep-champions", type=int, default=5,
                        help="Number of new-format promoted models to retain")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if (min(args.generations, args.games, args.pairs, args.epochs, args.min_pairs,
            args.keep_data, args.keep_champions) < 1
            or args.max_plies < 2 or not 0 < args.epsilon <= 1
            or not 0.5 < args.threshold <= 1):
        parser.error("Counts must be positive, max-plies >= 2, epsilon in (0,1], threshold in (0.5,1].")
    RUN.mkdir(exist_ok=True)
    if STATE.exists():
        state = json.loads(STATE.read_text(encoding="utf-8"))
        state["champion"] = portable_path(resolve_model(state["champion"]))
    else:
        base = ROOT / "chess_model.joblib"
        if not base.exists():
            raise FileNotFoundError(f"Starting model not found: {base}")
        state = {"next_generation": 1, "champion": portable_path(base), "history": []}
    with threadpool_limits(limits=2):
        for _ in range(args.generations):
            number = state["next_generation"]
            rng = random.Random(args.seed + number)
            np.random.seed(args.seed + number)
            print(f"Generation {number}; champion: {state['champion']}", flush=True)
            champion = joblib.load(resolve_model(state["champion"]))
            X, y = self_play(champion, args.games, rng, args.max_plies, args.epsilon)
            if not len(y):
                print("No finished self-play games; skipping candidate. Increase --max-plies or --games.", flush=True)
                state["history"].append({"generation": number, "promoted": False,
                                         "reason": "no completed self-play games"})
                state["next_generation"] = number + 1
                save_state(state)
                continue
            data_path = RUN / f"selfplay_v2_{number:03d}.npz"
            np.savez_compressed(data_path, X=X, y=y)
            # Legacy datasets may contain move-limit labels, so exclude them.
            xs, ys = [X], [y]
            for old in numbered_files("selfplay_v2_*.npz")[-args.keep_data:]:
                if old == data_path:
                    continue
                with np.load(old) as data:
                    xs.append(data["X"])
                    ys.append(data["y"])
            X_train, y_train = np.concatenate(xs), np.concatenate(ys)
            candidate = joblib.load(resolve_model(state["champion"]))
            for epoch in range(args.epochs):
                candidate.partial_fit(X_train, y_train)
                print(f"Training epoch {epoch + 1}/{args.epochs}", flush=True)
            wins, losses, draws, pair_scores, unfinished = tournament(
                candidate, champion, args.pairs, rng, args.max_plies)
            total = wins + losses + draws
            score = (wins + 0.5 * draws) / total if total else None
            promoted, p_value = promotion_test(pair_scores, args.threshold, args.min_pairs)
            if promoted:
                model_path = RUN / f"champion_v2_{number:03d}.joblib"
                joblib.dump(candidate, model_path)
                state["champion"] = portable_path(model_path)
            state["history"].append({"generation": number, "wins": wins, "losses": losses,
                                     "draws": draws, "score": score, "promoted": promoted,
                                     "unfinished_pairs": unfinished, "sign_test_p": p_value})
            state["next_generation"] = number + 1
            save_state(state)
            trim_new_files(args.keep_data, args.keep_champions, resolve_model(state["champion"]))
            score_text = f"{score:.3f}" if score is not None else "n/a"
            print(f"W/L/D {wins}/{losses}/{draws}; score {score_text}; "
                  f"unfinished pairs {unfinished}; p {p_value:.3f}; "
                  f"{'promoted' if promoted else 'champion retained'}", flush=True)
    print(f"Champion: {state['champion']}")


if __name__ == "__main__":
    main()
