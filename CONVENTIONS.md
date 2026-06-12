# Coding Conventions — 레토르트 멸균 최적화 ML

> 프로젝트: sterilization-ml | 버전: 1.0 | 최종 수정: 2026-06-11

---

## Quick Reference

- **포매터/린터**: `ruff format` + `ruff check` (설정: `ruff.toml`)
- **라인 길이**: 100자
- **따옴표**: 큰따옴표 `"`
- **타입 힌트**: 모든 공개 함수 필수, 파일 최상단 `from __future__ import annotations`
- **예외**: `src/exceptions.py` 계층 사용, **로깅**: `src/logging_config.py` + `structlog`

---

## 1. Code Style

| 항목 | 규칙 |
|------|------|
| 포매터 | `ruff format` (Black 호환) |
| 린터 | `ruff check` |
| 라인 길이 | 최대 100자 |
| 들여쓰기 | 4 스페이스 |
| 따옴표 | 큰따옴표 (`"`) |
| 세미콜론 | 사용 금지 |

```bash
# 포맷 적용
ruff format src/ tests/

# 린트 검사
ruff check src/ tests/

# 린트 자동 수정
ruff check --fix src/ tests/
```

---

## 2. Naming Convention

| 대상 | 규칙 | 예시 |
|------|------|------|
| 변수/함수 | `snake_case` | `batch_id`, `calculate_f_value` |
| 클래스 | `PascalCase` | `SensorReading`, `MLPipeline` |
| 상수 | `UPPER_SNAKE_CASE` | `F_VALUE_THRESHOLD` |
| 모듈/파일 | `snake_case` | `ml_feature.py` |
| 타입 별칭 | `PascalCase` | `BatchId = str` |
| 비공개 | `_` 접두사 | `_validate_internal` |
| ML 모델 파일 | `{model_type}_{version}_{date}` | `xgb_f_value_v1_20260610.pkl` |

---

## 3. Type Hints

- 모든 공개 함수/메서드에 타입 힌트 필수
- 반환값 타입 명시 (`-> None` 포함)
- 모든 파일 최상단에 `from __future__ import annotations`
- 복잡 타입은 `TypeAlias` 또는 `TypeVar` 활용

```python
from __future__ import annotations

from typing import TypeAlias

BatchId: TypeAlias = str

def process_batch(batch_id: BatchId, units: int) -> dict[str, float]:
    ...
```

---

## 4. Error Handling

예외 계층 (`src/exceptions.py` 참조):

```
SterilizationMLError
├── DataValidationError
│   ├── BatchValidationError
│   └── SensorDataError
├── PipelineError
│   ├── IngestionError
│   └── FeatureEngineeringError
├── ModelError
│   ├── ModelNotFoundError
│   └── PredictionError
└── QualityCheckError
```

사용 패턴:

```python
from src.exceptions import BatchValidationError, QualityCheckError

# 도메인 특화 예외 발생
raise BatchValidationError(batch_id=batch_id, message="invalid recipe_id")

# F값 기준 미달
raise QualityCheckError(batch_id=batch_id, f_value=5.2, threshold=6.0)
```

---

## 5. Logging

`src/logging_config.py` 참조. 모듈 상단에서 로거를 획득하고 배치 컨텍스트를 바인딩합니다.

```python
from src.logging_config import get_logger, bind_batch_context, clear_batch_context

logger = get_logger(__name__)

def process_batch(batch_id: str) -> None:
    bind_batch_context(batch_id)
    try:
        logger.info("batch_processing_started")
        logger.info("batch_processing_complete", f_value=8.5, duration_sec=3720)
    finally:
        clear_batch_context()
```

로그 레벨 기준:

| 레벨 | 사용 시점 |
|------|----------|
| `DEBUG` | 상세 처리 내역 (센서 값 파싱 등) |
| `INFO` | 주요 이벤트 (배치 시작/완료) |
| `WARNING` | 비정상이나 처리 가능 (F값 기준 근접) |
| `ERROR` | 처리 실패, 복구 가능 (단일 배치 실패) |
| `CRITICAL` | 시스템 전체 장애 (레토르트 연결 끊김) |

---

## 6. Import Organization

isort 기준 3-블록 구조:

```python
# 1. 표준 라이브러리
from __future__ import annotations
import os
from datetime import datetime

# 2. 서드파티
import pandas as pd
from pydantic import BaseModel

# 3. 프로젝트 내부
from src.schemas import Batch, SensorReading
from src.validators.rules import F_VALUE_THRESHOLD
```

---

## 7. Testing Conventions

| 항목 | 규칙 |
|------|------|
| 파일명 | `test_{module}.py` |
| 함수명 | `test_{행위}_{조건}__{예상결과}` |
| fixture | `tests/conftest.py`에 공통 fixture 정의 |
| 마킹 | `@pytest.mark.unit`, `@pytest.mark.integration`, `@pytest.mark.slow` |
| 샘플 데이터 | `tests/fixtures/` 하위 JSON/CSV |

함수명 예시:

```python
def test_batch_creation_with_valid_data__returns_batch(): ...
def test_quality_result_when_f_value_below_threshold__raises_quality_check_error(): ...
```

공통 fixture (`tests/conftest.py`):
- `valid_batch` — 유효한 `Batch` 인스턴스
- `valid_recipe` — 유효한 `ProcessRecipe` 인스턴스
- `valid_sensor_reading` — 유효한 `SensorReading` 인스턴스
- `sample_batch_id` — 표준 배치 ID 문자열

---

## 8. ML-specific Conventions

| 항목 | 규칙 |
|------|------|
| 모델 파일 경로 | `models/{type}/{version}/` |
| 실험 ID | `EXP-{YYYYMMDD}-{NNN}` |
| 하이퍼파라미터 | `configs/` 하위 YAML 파일로 분리 |
| 특성 중요도 문서 | `docs/ml/feature_importance_{date}.md` |
| 재현성 | `random_state=42` 고정 |

---

## Appendix: Tool Configuration References

| 도구 | 설정 파일 | 용도 |
|------|----------|------|
| ruff | `ruff.toml` | 린터/포매터 |
| pytest | `pyproject.toml` (`[tool.pytest.ini_options]`) | 테스트 러너 |
| structlog | `src/logging_config.py` | 구조화 로그 |
