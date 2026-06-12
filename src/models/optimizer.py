from __future__ import annotations

import json
from pathlib import Path
from typing import TypedDict

import numpy as np
import pandas as pd
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.pipeline import Pipeline

from src.logging_config import get_logger
from src.models.trainer import (
    MODEL_NAMES,
    build_pipeline,
    load_features,
    save_model,
)

logger = get_logger(__name__)

CV_FOLDS: int = 5

PARAM_GRID: dict[str, list] = {
    "model__n_estimators": [50, 100, 200],
    "model__max_depth": [3, 5, 7],
    "model__learning_rate": [0.05, 0.1, 0.2],
}


class CVResult(TypedDict):
    model_name: str
    cv_rmse_mean: float
    cv_rmse_std: float
    cv_r2_mean: float


def cross_validate(
    pipeline: Pipeline,
    X: pd.DataFrame,
    y: pd.Series,
    *,
    k: int = CV_FOLDS,
    model_name: str = "",
) -> CVResult:
    """K-Fold 교차검증. RMSE mean/std + R² mean 반환."""
    k_actual = min(k, len(X))
    rmse_scores = -cross_val_score(
        pipeline, X, y, cv=k_actual, scoring="neg_root_mean_squared_error"
    )
    r2_scores = cross_val_score(pipeline, X, y, cv=k_actual, scoring="r2")
    return CVResult(
        model_name=model_name,
        cv_rmse_mean=float(np.mean(rmse_scores)),
        cv_rmse_std=float(np.std(rmse_scores)),
        cv_r2_mean=float(np.mean(r2_scores)),
    )


def tune_hyperparameters(
    X: pd.DataFrame,
    y: pd.Series,
    *,
    cv: int = CV_FOLDS,
) -> tuple[Pipeline, dict[str, object]]:
    """XGBoost GridSearchCV. (최적 Pipeline, best_params) 반환.

    데이터가 cv보다 적으면 cv=len(X)로 자동 축소.
    """
    cv_actual = min(cv, len(X))
    pipe = build_pipeline("xgboost")
    grid = GridSearchCV(
        pipe,
        PARAM_GRID,
        cv=cv_actual,
        scoring="neg_root_mean_squared_error",
        refit=True,
        n_jobs=-1,
    )
    grid.fit(X, y)
    logger.info("hyperparameter_tuning_complete", best_params=grid.best_params_)
    return grid.best_estimator_, dict(grid.best_params_)


def select_best_model(
    cv_results: list[CVResult],
    trained_pipelines: dict[str, Pipeline],
) -> tuple[str, Pipeline]:
    """cv_rmse_mean 최소인 모델 선택. (model_name, pipeline) 반환."""
    if not cv_results:
        raise ValueError("No cv_results to select from")
    if not trained_pipelines:
        raise ValueError("No pipelines to select from")
    best = min(cv_results, key=lambda r: r["cv_rmse_mean"])
    best_name = best["model_name"]
    return best_name, trained_pipelines[best_name]


def save_cv_results(cv_results: list[CVResult], output_path: Path) -> None:
    """cv_results → JSON 저장. 부모 디렉토리 자동 생성."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(cv_results, f, indent=2, ensure_ascii=False)
    logger.info("cv_results_saved", path=str(output_path))


def run_optimization(
    parquet_path: Path,
    output_dir: Path,
) -> dict[str, object]:
    """전체 최적화 파이프라인.

    1. load_features → X, y
    2. 기본 모델 2종 cross_validate
    3. XGBoost tune_hyperparameters
    4. select_best_model (CV + tuned XGB 포함)
    5. best_model.joblib + cv_results.json 저장
    """
    X, y = load_features(parquet_path)
    if X.empty:
        raise ValueError("No features to optimize")

    logger.info("optimization_started", parquet=str(parquet_path), n_samples=len(X))

    all_cv: list[CVResult] = []
    all_pipelines: dict[str, Pipeline] = {}

    for name in MODEL_NAMES:
        pipe = build_pipeline(name)
        cv_result = cross_validate(pipe, X, y, model_name=name)
        all_cv.append(cv_result)
        pipe.fit(X, y)
        all_pipelines[name] = pipe
        logger.info(
            "cv_complete",
            model=name,
            rmse_mean=round(cv_result["cv_rmse_mean"], 4),
            rmse_std=round(cv_result["cv_rmse_std"], 4),
        )

    tuned_pipe, best_params = tune_hyperparameters(X, y)
    cv_tuned = cross_validate(tuned_pipe, X, y, model_name="xgboost_tuned")
    all_cv.append(cv_tuned)
    all_pipelines["xgboost_tuned"] = tuned_pipe
    logger.info(
        "cv_complete",
        model="xgboost_tuned",
        rmse_mean=round(cv_tuned["cv_rmse_mean"], 4),
        rmse_std=round(cv_tuned["cv_rmse_std"], 4),
    )

    best_name, best_pipeline = select_best_model(all_cv, all_pipelines)
    output_dir.mkdir(parents=True, exist_ok=True)
    save_model(best_pipeline, output_dir / "best_model.joblib")
    save_cv_results(all_cv, output_dir / "cv_results.json")

    logger.info("optimization_complete", best_model=best_name)
    return {"best_model": best_name, "cv_results": all_cv, "best_params": best_params}
