from __future__ import annotations

from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.logging_config import get_logger
from src.pipelines.feature_engineering import SensorFeatures, engineer_features_for_batch
from src.pipelines.ingestion import ingest_batch
from src.pipelines.label_processor import load_quality_csv, process_labels
from src.schemas.batch import Batch
from src.schemas.ml_feature import MLFeature

logger = get_logger(__name__)

_DEFAULT_TARGET_TEMP = 121.0  # TODO: look up from recipe in a future phase


def load_batch_meta(batches_csv: Path) -> list[Batch]:
    """batches.csv → Batch 리스트 로드."""
    df = pd.read_csv(batches_csv)
    batches: list[Batch] = []
    for _, row in df.iterrows():
        batches.append(
            Batch(
                batch_id=str(row["batch_id"]),
                product_code=str(row["product_code"]),
                product_name=str(row["product_name"]),
                retort_id=str(row["retort_id"]),
                operator_id=str(row["operator_id"]),
                started_at=pd.to_datetime(row["started_at"]).to_pydatetime(),
                ended_at=pd.to_datetime(row["ended_at"]).to_pydatetime(),
                recipe_id=str(row["recipe_id"]),
                total_units=int(row["total_units"]),
            )
        )
    return batches


def features_to_dataframe(ml_features: list[MLFeature]) -> pd.DataFrame:
    """MLFeature 리스트 → pandas DataFrame 변환."""
    return pd.DataFrame([f.model_dump() for f in ml_features])


def save_features(df: pd.DataFrame, output_path: Path) -> None:
    """DataFrame → Parquet 저장."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(df)
    pq.write_table(table, output_path)
    logger.info("features_saved", path=str(output_path), rows=len(df))


def run_pipeline(
    raw_dir: Path,
    output_path: Path,
    target_temperature: float = _DEFAULT_TARGET_TEMP,
) -> pd.DataFrame:
    """전체 ETL 파이프라인 실행.

    raw_dir 구조:
        sensors_<BATCH_ID>.csv  — 배치별 센서 CSV
        quality_results.csv     — 품질 검사 결과
        batches.csv             — 배치 메타데이터
    """
    logger.info("pipeline_started", raw_dir=str(raw_dir))

    batches = load_batch_meta(raw_dir / "batches.csv")
    quality_map = load_quality_csv(raw_dir / "quality_results.csv")

    features_map: dict[str, SensorFeatures] = {}
    for batch in batches:
        csv_path = raw_dir / f"sensors_{batch.batch_id}.csv"
        if not csv_path.exists():
            logger.warning("sensor_csv_missing", batch_id=batch.batch_id)
            continue
        readings = ingest_batch(batch.batch_id, csv_path)
        features_map[batch.batch_id] = engineer_features_for_batch(
            batch.batch_id, readings, target_temperature
        )

    ml_features = process_labels(features_map, quality_map)
    df = features_to_dataframe(ml_features)
    save_features(df, output_path)

    logger.info("pipeline_complete", batches_processed=len(ml_features))
    return df
