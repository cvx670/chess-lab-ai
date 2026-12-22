# Chess Lab AI

Play chess against a neural-network bot in your browser or run the Python desktop game locally. The project includes a chess rules engine, a position evaluator, and a self-play training loop.

## Live demo

**[Play Chess Lab AI](https://cvx670.github.io/chess-lab-ai/)** 

You play White. Select a piece and then a highlighted destination. Use **Undo move** to take back a turn, **New game** to restart, and the search-depth selector to adjust the bot's lookahead. Pawn promotion prompts for a piece.

## Run locally

Install Python 3.10 or newer, then run the following from the project directory.

```bash
python -m venv .venv
```

Activate the environment with ` .venv\Scripts\Activate.ps1` on Windows PowerShell or `source .venv/bin/activate` on macOS and Linux.

```bash
python -m pip install -r requirements.txt
python chessMain.py
```

The desktop game uses Pygame. Click a white piece and its destination to move. Press the down arrow to undo a turn. When a pawn reaches the last rank, choose Q, R, B, or N.

To serve the browser demo locally, run `python -m http.server 8000 --directory docs` and open [localhost:8000](http://localhost:8000/).

## How it works

- **Rules engine** — `chessEngine.py` tracks legal moves, check, castling, en passant, promotion, and draw conditions.
- **Bot** — `chessBot.py` uses alpha-beta search and a scikit-learn multilayer perceptron to evaluate positions.
- **Model** — `champion.joblib` is the saved champion used by the desktop bot. The browser uses its exported weights in `docs/model.json`.
- **Training** — `prepare_data.py` encodes game positions, `trainBot.py` trains an initial evaluator, and `generationLoop.py` trains and compares candidates through self-play.
- **Browser demo** — `docs/` contains a standalone HTML, CSS, and JavaScript game with local model inference. It runs on GitHub Pages.

The evaluator encodes 12 piece planes and the side to move into 769 inputs. Model predictions are approximate position scores. Search depth and the compact model limit playing strength.

## Training

The original game CSV, generated datasets, and generation history are excluded from this repository. To train from game results, obtain `games.csv` from the [Chess Games dataset](https://www.kaggle.com/datasets/datasnaek/chess) and place it in the project root.

```bash
python prepare_data.py
python trainBot.py
python generationLoop.py --generations 3
```

The generation loop starts from `chess_model.joblib` when no local generation state exists. It writes checkpoints and state under `generations/`. The desktop bot uses the local champion from that state when available. Run `python generationLoop.py --help` for training options.

To refresh the browser model after training, run `python export_demo_model.py --model path/to/champion.joblib`.

## Tests

```bash
python -m unittest -v
```

## Project layout

```text
chessMain.py          Pygame desktop interface
chessEngine.py        Chess rules and game state
chessBot.py           Evaluation and move search
champion.joblib       Desktop champion model
chess_model.joblib    Initial training model
prepare_data.py       CSV position encoding
trainBot.py           Initial model training
generationLoop.py     Self-play and candidate tournaments
test_chess_project.py  Automated tests
images/               Desktop piece images
docs/                 Browser demo and exported model
```
