from __future__ import annotations

from pathlib import Path

import pandas as pd
import pandera.pandas as pa

from src.exceptions import IngestionError
from src.logging_config import bind_batch_context, clear_batch_context, get_logger
from src.schemas.dataframes import sensor_df_schema
from src.schemas.enums import ProcessPhase
from src.schemas.sensor import SensorReading

logger = get_logger(__name__)


def load_sensor_csv(path: Path) -> pd.DataFrame:
    """CSV 파일 로드. 파일 없음/빈 파일 시 IngestionError."""
    if not path.exists():
        raise IngestionError(source=str(path), message=f"File not found: {path}")
    df = pd.read_csv(path)
    if df.empty:
        raise IngestionError(source=str(path), message="Empty sensor data")
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True).dt.as_unit("ns")
    return df


def validate_sensor_df(df: pd.DataFrame, source: str = "") -> pd.DataFrame:
    """Pandera sensor_df_schema 검증. 실패 시 IngestionError."""
    try:
        return sensor_df_schema.validate(df)
    except pa.errors.SchemaError as e:
        raise IngestionError(source=source, message=str(e)) from e


def to_sensor_readings(df: pd.DataFrame) -> list[SensorReading]:
    """검증된 DataFrame → SensorReading 리스트 변환."""
    readings: list[SensorReading] = []
    for i, row in df.iterrows():
        readings.append(
            SensorReading(
                reading_id=f"READ-{i:06d}",
                batch_id=str(row["batch_id"]),
                timestamp=row["timestamp"].to_pydatetime(),
                phase=ProcessPhase(row["phase"]),
                temperature=float(row["temperature"]),
                pressure=float(row["pressure"]),
                elapsed_minutes=float(row["elapsed_minutes"]),
            )
        )
    return readings


def ingest_batch(batch_id: str, csv_path: Path) -> list[SensorReading]:
    """단일 배치 CSV를 로드·검증·변환하는 진입점."""
    bind_batch_context(batch_id)
    try:
        logger.info("ingestion_started", path=str(csv_path))
        df = load_sensor_csv(csv_path)
        df = validate_sensor_df(df, source=str(csv_path))
        readings = to_sensor_readings(df)
        logger.info("ingestion_complete", row_count=len(readings))
        return readings
    finally:
        clear_batch_context()
