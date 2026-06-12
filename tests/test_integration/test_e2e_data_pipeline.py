from __future__ import annotations

import pandas as pd
import pytest

from src.models.trainer import FEATURE_COLS
from src.pipelines.pipeline import run_pipeline


@pytest.mark.e2e
def test_e2e_data_pipeline_produces_features_parquet(sample_raw_dir, tmp_path):
    """FR-01: raw CSV dir → run_pipeline → features.parquet with correct schema."""
    output_path = tmp_path / "pipeline_features.parquet"

    df = run_pipeline(sample_raw_dir, output_path)

    assert output_path.exists(), "run_pipeline did not create features.parquet"

    loaded = pd.read_parquet(output_path)
    for col in FEATURE_COLS:
        assert col in loaded.columns, f"Missing feature column: {col}"

    assert len(loaded) > 0, "features.parquet has no rows"
    assert len(df) == len(loaded), "returned DataFrame length differs from saved parquet"
    assert "calculated_f_value" in loaded.columns, "Missing column: calculated_f_value"
