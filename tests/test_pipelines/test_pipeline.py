from __future__ import annotations

from pathlib import Path

import pytest

from src.pipelines.pipeline import run_pipeline

SAMPLE_DIR = Path("data/raw/sample")


@pytest.mark.integration
def test_run_pipeline_produces_dataframe(tmp_path: Path) -> None:
    output = tmp_path / "features.parquet"
    df = run_pipeline(raw_dir=SAMPLE_DIR, output_path=output)
    assert len(df) == 2
    expected_cols = {
        "batch_id",
        "max_temperature",
        "min_temperature",
        "mean_hold_temperature",
        "calculated_f_value",
    }
    assert expected_cols.issubset(set(df.columns))


@pytest.mark.integration
def test_run_pipeline_saves_parquet(tmp_path: Path) -> None:
    output = tmp_path / "sub" / "features.parquet"
    run_pipeline(raw_dir=SAMPLE_DIR, output_path=output)
    assert output.exists()
    assert output.stat().st_size > 0
