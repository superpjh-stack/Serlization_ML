from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.exceptions import IngestionError
from src.pipelines.ingestion import (
    ingest_batch,
    load_sensor_csv,
    validate_sensor_df,
)
from src.schemas.enums import ProcessPhase

SAMPLE_DIR = Path("data/raw/sample")


@pytest.mark.unit
def test_load_sensor_csv_returns_utc_timestamps() -> None:
    df = load_sensor_csv(SAMPLE_DIR / "sensors_BATCH-20260611-001.csv")
    assert str(df["timestamp"].dtype) == "datetime64[ns, UTC]"
    assert len(df) == 20


@pytest.mark.unit
def test_load_sensor_csv_missing_file_raises() -> None:
    with pytest.raises(IngestionError):
        load_sensor_csv(Path("data/raw/sample/nonexistent.csv"))


@pytest.mark.unit
def test_validate_sensor_df_rejects_bad_schema() -> None:
    bad_df = pd.DataFrame({"col_a": [1, 2], "col_b": [3, 4]})
    with pytest.raises(IngestionError):
        validate_sensor_df(bad_df, source="test")


@pytest.mark.integration
def test_ingest_batch_returns_correct_readings() -> None:
    batch_id = "BATCH-20260611-001"
    readings = ingest_batch(batch_id, SAMPLE_DIR / f"sensors_{batch_id}.csv")
    assert len(readings) == 20
    assert all(r.batch_id == batch_id for r in readings)
    phases = {r.phase for r in readings}
    assert phases == {ProcessPhase.COME_UP, ProcessPhase.HOLD, ProcessPhase.COOLING}
