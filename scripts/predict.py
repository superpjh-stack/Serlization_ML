#!/usr/bin/env python
"""CLI: Parquet 입력 → F₀ 예측 + 합격/불합격 CSV 출력"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd

from src.logging_config import get_logger
from src.models.predictor import load_model, predict_f_value, predict_pass_fail
from src.models.trainer import FEATURE_COLS
from src.validators.rules import F_VALUE_THRESHOLD

logger = get_logger(__name__)


def _confidence(predicted: float, threshold: float) -> str:
    return "HIGH" if abs(predicted - threshold) > 2.0 else "LOW"


def main() -> None:
    parser = argparse.ArgumentParser(description="멸균 F₀ 예측")
    parser.add_argument("--parquet", type=Path, required=True, help="피처 Parquet 경로")
    parser.add_argument("--model", type=Path, required=True, help="joblib 모델 경로")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/predictions/predictions.csv"),
        help="출력 CSV 경로",
    )
    parser.add_argument("--threshold", type=float, default=F_VALUE_THRESHOLD, help="합격 기준 F₀")
    args = parser.parse_args()

    if not args.parquet.exists():
        logger.error("parquet_not_found", path=str(args.parquet))
        sys.exit(1)
    if not args.model.exists():
        logger.error("model_not_found", path=str(args.model))
        sys.exit(1)

    try:
        pipeline = load_model(args.model)
        df = pd.read_parquet(args.parquet)
        logger.info("prediction_started", n_rows=len(df), model=str(args.model))

        records = []
        for _, row in df.iterrows():
            features = row[FEATURE_COLS].to_dict()
            predicted = predict_f_value(pipeline, features)
            pass_fail = predict_pass_fail(pipeline, features, threshold=args.threshold)
            records.append(
                {
                    "batch_id": row.get("batch_id", ""),
                    "predicted_f_value": round(predicted, 4),
                    "pass_fail": pass_fail,
                    "confidence": _confidence(predicted, args.threshold),
                }
            )

        result_df = pd.DataFrame(records)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        result_df.to_csv(args.output, index=False)

        n_pass = result_df["pass_fail"].sum()
        logger.info(
            "prediction_complete",
            n_total=len(result_df),
            n_pass=int(n_pass),
            n_fail=int(len(result_df) - n_pass),
            output=str(args.output),
        )
        print(f"Predictions saved: {args.output} ({len(result_df)} rows)")
    except Exception as exc:
        logger.error("prediction_failed", error=str(exc))
        sys.exit(1)


if __name__ == "__main__":
    main()
