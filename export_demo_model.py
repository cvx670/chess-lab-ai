"""Export a trained scikit-learn ReLU MLP for the browser demo."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=ROOT / "champion.joblib")
    args = parser.parse_args()
    model = joblib.load(args.model)
    if model.activation != "relu" or model.out_activation_ != "identity":
        raise ValueError("The demo expects ReLU hidden layers and an identity output.")
    if model.coefs_[0].shape[0] != 769 or model.coefs_[-1].shape[1] != 1:
        raise ValueError("The demo expects 769 inputs and one output.")
    data = {
        "weights": [np.round(w.astype(float), 7).tolist() for w in model.coefs_],
        "biases": [np.round(b.astype(float), 7).tolist() for b in model.intercepts_],
    }
    (ROOT / "docs" / "model.json").write_text(
        json.dumps(data, separators=(",", ":")), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
