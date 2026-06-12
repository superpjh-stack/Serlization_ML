#!/usr/bin/env python
"""CLI: 멸균 ML 모델 훈련 (+ 선택적 최적화)"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from src.logging_config import get_logger
from src.models.optimizer import run_optimization
from src.models.trainer import run_training

logger = get_logger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="멸균 ML 모델 훈련")
    parser.add_argument("--parquet", type=Path, required=True, help="피처 Parquet 경로")
    parser.add_argument(
        "--output-dir", type=Path, default=Path("models"), help="모델 저장 디렉토리"
    )
    parser.add_argument(
        "--optimize",
        action="store_true",
        help="GridSearchCV 최적화 실행 (best_model.joblib 저장)",
    )
    args = parser.parse_args()

    if not args.parquet.exists():
        logger.error("parquet_not_found", path=str(args.parquet))
        sys.exit(1)

    try:
        if args.optimize:
            result = run_optimization(args.parquet, args.output_dir)
            print(f"Best model: {result['best_model']}")
            print(f"Saved: {args.output_dir / 'best_model.joblib'}")
        else:
            results = run_training(args.parquet, args.output_dir)
            for name, metrics in results.items():
                print(f"{name}: RMSE={metrics['rmse']:.4f}, R²={metrics['r2']:.4f}")
    except Exception as exc:
        logger.error("training_failed", error=str(exc))
        sys.exit(1)


if __name__ == "__main__":
    main()
