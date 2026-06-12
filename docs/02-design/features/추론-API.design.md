# [Design] 추론 API

> PDCA Phase: Design | Feature: 추론-API | Created: 2026-06-11
> Plan: `docs/01-plan/features/추론-API.plan.md`

---

## 1. 아키텍처 개요

```
HTTP Client
    │
    ▼ POST /predict   POST /predict/batch   GET /health
  src/api/app.py  (FastAPI + lifespan)
    │
    ├── schemas.py (PredictRequest, PredictResponse, BatchPredictResponse, HealthResponse)
    │
    └── src/models/predictor.py
        ├── load_model(model_path)
        ├── predict_f_value(pipeline, features)
        └── predict_pass_fail(pipeline, features, threshold)
```

---

## 2. 모듈 설계

### 2.1 `src/api/schemas.py`

```python
class PredictRequest(BaseModel):
    batch_id: str = ""
    max_temperature: float
    min_temperature: float
    mean_hold_temperature: float
    std_hold_temperature: float
    mean_hold_pressure: float
    pressure_stability: float
    actual_hold_duration: float
    come_up_duration: float
    cooling_duration: float
    temp_overshoot: float

class PredictResponse(BaseModel):
    batch_id: str
    predicted_f_value: float
    pass_fail: bool
    confidence: str   # "HIGH" | "LOW"

class BatchPredictRequest(BaseModel):
    items: list[PredictRequest]

class BatchPredictResponse(BaseModel):
    results: list[PredictResponse]
    total: int
    n_pass: int
    n_fail: int

class HealthResponse(BaseModel):
    status: str        # "ok" | "degraded"
    model_loaded: bool
    model_path: str
```

**Pydantic v2**: `model_config = ConfigDict(extra="forbid")` — 미정의 필드 거부

---

### 2.2 `src/api/app.py`

#### lifespan

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    model_path = Path(os.environ.get("MODEL_PATH", "models/best_model.joblib"))
    try:
        app.state.model = load_model(model_path)
        app.state.model_path = str(model_path)
        logger.info("model_loaded", path=str(model_path))
    except ModelNotFoundError:
        app.state.model = None
        app.state.model_path = str(model_path)
        logger.warning("model_not_found", path=str(model_path))
    yield
    app.state.model = None
```

#### 엔드포인트

```python
app = FastAPI(title="멸균 F₀ 추론 API", version="1.0.0", lifespan=lifespan)

@app.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    """모델 로드 상태 반환."""

@app.post("/predict", response_model=PredictResponse)
def predict(body: PredictRequest, request: Request) -> PredictResponse:
    """단일 배치 F₀ 예측.
    
    모델 미로드 시 503 HTTPException 반환.
    """

@app.post("/predict/batch", response_model=BatchPredictResponse)
def predict_batch(body: BatchPredictRequest, request: Request) -> BatchPredictResponse:
    """복수 배치 F₀ 예측.
    
    모델 미로드 시 503 HTTPException 반환.
    """
```

#### 내부 헬퍼

```python
def _confidence(predicted: float, threshold: float) -> str:
    return "HIGH" if abs(predicted - threshold) > 2.0 else "LOW"

def _predict_one(pipeline, req: PredictRequest, threshold: float) -> PredictResponse:
    features = req.model_dump(exclude={"batch_id"})
    predicted = predict_f_value(pipeline, features)
    pass_fail = predict_pass_fail(pipeline, features, threshold=threshold)
    return PredictResponse(
        batch_id=req.batch_id,
        predicted_f_value=round(predicted, 4),
        pass_fail=pass_fail,
        confidence=_confidence(predicted, threshold),
    )
```

#### HTTP 상태코드

| 상황 | 코드 |
|------|------|
| 예측 성공 | 200 |
| 입력 필드 누락/타입 오류 | 422 (FastAPI 자동) |
| 모델 미로드 | 503 |

---

### 2.3 `tests/test_api/test_app.py`

**테스트 클라이언트**: `starlette.testclient.TestClient` (동기, pytest-asyncio 불필요)

**Fixture**:
```python
@pytest.fixture
def client(tmp_path):
    # 합성 데이터로 모델 훈련 → tmp_path/best_model.joblib
    # MODEL_PATH 환경변수 설정 후 TestClient 반환
    ...
```

| 테스트 | 마크 | 검증 내용 |
|--------|------|----------|
| `test_predict_returns_200_with_valid_features` | `@pytest.mark.integration` | 200 + PredictResponse 필드 |
| `test_predict_returns_422_with_missing_feature` | `@pytest.mark.unit` | 422 응답 |
| `test_health_returns_model_loaded_true` | `@pytest.mark.unit` | `model_loaded=True` |
| `test_predict_batch_returns_list_response` | `@pytest.mark.integration` | `results` list + total/n_pass/n_fail |

---

## 3. 환경 변수

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `MODEL_PATH` | `models/best_model.joblib` | 로드할 모델 경로 |
| `F0_THRESHOLD` | `6.0` | 합격 기준 F₀ (선택적) |

---

## 4. 의존성 추가

`pyproject.toml`에 추가:
```toml
"fastapi>=0.111",
"uvicorn[standard]>=0.29",
"httpx>=0.27",
```

`pytest-asyncio`는 불필요 — `TestClient`(동기)로 충분.

---

## 5. 실행 방법

```bash
# 개발 서버 실행
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000

# 모델 경로 지정
MODEL_PATH=models/best_model.joblib uvicorn src.api.app:app --reload
```

---

## 6. 구현 순서

```
1. pyproject.toml 의존성 추가 + pip install
2. src/api/__init__.py
3. src/api/schemas.py
4. src/api/app.py
5. tests/test_api/__init__.py
6. tests/test_api/test_app.py
```

---

## 7. 성공 기준

| 기준 | 목표 |
|------|------|
| 테스트 통과 | 4개 신규 + 45개 기존 = 49/49 |
| POST /predict | 200 + PredictResponse |
| POST /predict/batch | 200 + BatchPredictResponse |
| GET /health | 200 + model_loaded=true |
| 모델 없음 | 503 반환 |

---

*PDCA Status: Plan ✅ → Design ✅ → Do ⏳ → Check ⏳ → Act ⏳*
