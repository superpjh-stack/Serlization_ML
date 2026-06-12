"""Pandera DataFrame schemas for bulk sensor data validation."""

from pandera.pandas import Check, Column, DataFrameSchema

sensor_df_schema = DataFrameSchema(
    {
        "batch_id": Column(str),
        "timestamp": Column("datetime64[ns, UTC]"),
        "phase": Column(str, Check.isin(["come_up", "hold", "cooling"])),
        "temperature": Column(float, Check.in_range(0.0, 150.0)),
        "pressure": Column(float, Check.ge(0.0)),
        "elapsed_minutes": Column(float, Check.ge(0.0)),
    },
    name="sensor_df_schema",
    description="Validates bulk SensorReading DataFrames for ML pipeline ingestion.",
)
