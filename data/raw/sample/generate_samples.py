from __future__ import annotations

import random
import math
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


FEATURE_COLS = [
    "max_temperature",
    "min_temperature",
    "mean_hold_temperature",
    "std_hold_temperature",
    "mean_hold_pressure",
    "pressure_stability",
    "actual_hold_duration",
    "come_up_duration",
    "cooling_duration",
    "temp_overshoot",
]
LABEL_COL = "calculated_f_value"
_TARGET_TEMP = 121.1


def _f0_approx(mean_hold_temp: float, hold_duration: float, noise: float) -> float:
    """물리 근사: F₀ ≈ hold_duration × 10^((T − 121.1) / 10)."""
    return max(0.0, hold_duration * (10 ** ((mean_hold_temp - _TARGET_TEMP) / 10)) + noise)


def generate_synthetic_features(n_batches: int = 20, seed: int = 42) -> pd.DataFrame:
    """물리적으로 타당한 합성 MLFeature DataFrame 생성."""
    rng = random.Random(seed)
    rows = []
    for i in range(n_batches):
        mean_hold_temp = rng.uniform(113.0, 123.0)
        hold_duration = rng.uniform(20.0, 40.0)
        come_up = rng.uniform(15.0, 25.0)
        cooling = rng.uniform(10.0, 20.0)
        std_temp = rng.uniform(0.1, 0.5)
        pressure = 200.0 + (mean_hold_temp - 121.0) * 2.0
        pressure_stab = rng.uniform(0.1, 0.5)
        noise = rng.gauss(0.0, 0.3)

        rows.append({
            "batch_id": f"BATCH-SYN-{i:03d}",
            "max_temperature": mean_hold_temp + abs(rng.gauss(0.5, 0.3)),
            "min_temperature": rng.uniform(20.0, 30.0),
            "mean_hold_temperature": mean_hold_temp,
            "std_hold_temperature": std_temp,
            "mean_hold_pressure": pressure,
            "pressure_stability": pressure_stab,
            "actual_hold_duration": hold_duration,
            "come_up_duration": come_up,
            "cooling_duration": cooling,
            "temp_overshoot": mean_hold_temp - _TARGET_TEMP,
            LABEL_COL: _f0_approx(mean_hold_temp, hold_duration, noise),
        })
    return pd.DataFrame(rows)


def save_synthetic_parquet(df: pd.DataFrame, output_path: Path) -> None:
    """합성 데이터를 Parquet으로 저장."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(df)
    pq.write_table(table, output_path)


if __name__ == "__main__":
    df = generate_synthetic_features(n_batches=20, seed=42)
    out = Path("data/processed/features.parquet")
    save_synthetic_parquet(df, out)
    print(f"Saved {len(df)} rows → {out}")
    print(df[[LABEL_COL]].describe().to_string())
