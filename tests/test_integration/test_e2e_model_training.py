from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

import pandas as pd
import pytest

from src.models.predictor import load_model


@pytest.mark.e2e
def test_e2e_training_saves_joblib_files(trained_models_dir):
    """FR-02: synthetic parquet → run_training → .joblib file exists and is loadable."""
    joblib_files = list(trained_models_dir.glob("*.joblib"))
    assert len(joblib_files) >= 1, "No .joblib files found after training"

    pipeline = load_model(joblib_files[0])
    assert pipeline is not None, f"load_model returned None for {joblib_files[0]}"


@pytest.mark.e2e
def test_e2e_predict_logic_produces_csv(trained_models_dir, synthetic_parquet, tmp_path):
    """FR-03: scripts/predict.py CLI → predictions.csv with required columns and row count."""
    model_path = trained_models_dir / "linear_regression.joblib"
    output_csv = tmp_path / "predictions.csv"

    project_root = Path(__file__).parents[2]
    env = os.environ.copy()
    env["PYTHONPATH"] = str(project_root)
    result = subprocess.run(
        [
            sys.executable,
            "scripts/predict.py",
            "--parquet",
            str(synthetic_parquet),
            "--model",
            str(model_path),
            "--output",
            str(output_csv),
        ],
        capture_output=True,
        text=True,
        cwd=project_root,
        env=env,
    )

    assert result.returncode == 0, f"scripts/predict.py failed:\n{result.stderr}"
    assert output_csv.exists(), "predictions.csv was not created by CLI"

    pred_df = pd.read_csv(output_csv)
    input_df = pd.read_parquet(synthetic_parquet)

    for col in ("batch_id", "predicted_f_value", "pass_fail", "confidence"):
        assert col in pred_df.columns, f"Missing column: {col}"
    assert len(pred_df) == len(input_df), f"Row count mismatch: {len(pred_df)} != {len(input_df)}"
    assert pred_df["confidence"].isin({"HIGH", "LOW"}).all(), "confidence must be HIGH or LOW"
