import csv
import copy
from pathlib import Path
import numpy as np
import joblib
from sklearn.neural_network import MLPRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_squared_error

ROOT = Path(__file__).resolve().parent


def main():
    with np.load(ROOT / 'dataset.npz') as data:
        X, y = data['X'], data['y']

    # prepare_data.py appends one position per ply after the first four.
    groups = []
    with open(ROOT / 'games.csv', encoding='utf-8', newline='') as f:
        for i, row in enumerate(csv.DictReader(f)):
            if i >= 2000:
                break
            if row['winner'] in ('white', 'black', 'draw'):
                groups.extend([i] * max(0, len(row['moves'].split()) - 4))
    groups = np.asarray(groups)
    if len(groups) != len(y):
        raise ValueError('Game groups do not match dataset. Regenerate with prepare_data.py.')
    # Discount distant final outcomes. The raw dataset remains unchanged.
    ends = np.r_[np.flatnonzero(groups[1:] != groups[:-1]), len(groups) - 1]
    start = 0
    y = y.copy()
    for end in ends:
        y[start:end + 1] *= 0.98 ** np.arange(end - start, -1, -1)
        start = end + 1
    trainval, test = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42).split(X, y, groups))
    a, b = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=43).split(X[trainval], y[trainval], groups[trainval]))
    train, validation = trainval[a], trainval[b]
    model = MLPRegressor(hidden_layer_sizes=(64, 32), batch_size=256, alpha=1.0,
                         max_iter=1, random_state=42, solver='adam')
    best_error = float('inf')
    best_model = None
    for epoch in range(10):
        model.partial_fit(X[train], y[train])
        error = mean_squared_error(y[validation], model.predict(X[validation]))
        print(f'Epoch {epoch + 1}: validation MSE {error:.4f}', flush=True)
        if error < best_error:
            best_error, best_model = error, copy.deepcopy(model)
    model = best_model
    predictions = model.predict(X[test])
    print('Test MSE:', mean_squared_error(y[test], predictions))
    print('Baseline MSE:', mean_squared_error(y[test], np.full_like(y[test], y[train].mean())))
    joblib.dump(model, ROOT / 'chess_model.joblib')


if __name__ == '__main__':
    main()
