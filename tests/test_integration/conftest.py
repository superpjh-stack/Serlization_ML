from __future__ import annotations

from pathlib import Path
import shutil

import pytest

from data.raw.sample.generate_samples import generate_synthetic_features, save_synthetic_parquet
from src.models.trainer import run_training

_SAMPLE_RAW_DIR = Path("data/raw/sample")


@pytest.fixture
def sample_raw_dir(tmp_path: Path) -> Path:
    """Copy sample CSV files to an isolated tmp directory for pipeline E2E tests."""
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    for csv_file in _SAMPLE_RAW_DIR.glob("*.csv"):
        shutil.copy(csv_file, raw_dir / csv_file.name)
    return raw_dir


@pytest.fixture
def synthetic_parquet(tmp_path: Path) -> Path:
    """Generate 20-batch synthetic features and save as Parquet."""
    df = generate_synthetic_features(n_batches=20, seed=42)
    parquet_path = tmp_path / "features.parquet"
    save_synthetic_parquet(df, parquet_path)
    return parquet_path


@pytest.fixture
def trained_models_dir(tmp_path: Path, synthetic_parquet: Path) -> Path:
    """Train linear_regression model from synthetic features; return model directory."""
    model_dir = tmp_path / "models"
    model_dir.mkdir()
    run_training(synthetic_parquet, model_dir, model_names=["linear_regression"])
    return model_dir


@pytest.fixture
def api_client(trained_models_dir: Path, monkeypatch):
    """Provide a synchronous TestClient with the trained model loaded via env var."""
    from starlette.testclient import TestClient

    from src.api.app import app

    model_path = trained_models_dir / "linear_regression.joblib"
    monkeypatch.setenv("MODEL_PATH", str(model_path))
    with TestClient(app) as client:
        yield client
