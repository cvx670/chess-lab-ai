"""Resolve both portable and older saved champion paths."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def resolve_model(path):
    path = Path(path)
    if not path.is_absolute():
        return ROOT / path
    # Prefer the local copy when an older state contains an absolute path.
    if path.name == "chess_model.joblib":
        return ROOT / path.name
    local = ROOT / "generations" / path.name
    return local if local.exists() or not path.exists() else path


def portable_path(path):
    return str(Path(path).resolve().relative_to(ROOT))
