# [Report] 추론 API 완료 보고서

> **PDCA Phase**: Report | **Feature**: 추론-API | **Completed**: 2026-06-11
> **Match Rate**: 98% | **Tests**: 49/49 통과 | **Iterations**: 0
> **Status**: ✅ 완료 — 모든 설계 요구사항 충족

---

## 1. 요약

**추론 API** 피처는 성공적으로 완료되었습니다. 이전 단계의 학습 모델(`best_model.joblib`)을 FastAPI로 서빙하여 HTTP REST API를 통한 실시간 F₀ 예측을 가능하게 했습니다.

### 핵심 성과

| 항목 | 결과 |
|------|------|
| **설계 대비 일치도** | 98% (36/37 항목 충족) |
| **테스트 통과** | 49/49 (신규 4 + 기존 45) |
| **구현 파일** | 5개 (schemas.py, app.py, __init__.py, test_app.py, pyproject.toml 업데이트) |
| **엔드포인트** | 3종 (GET /health, POST /predict, POST /predict/batch) |
| **반복 횟수** | 0회 (초회 통과) |

---

## 2. 구현 산출물

| 파일 | 역할 |
|------|------|
| `src/api/schemas.py` | Pydantic 요청/응답 모델 5종 |
| `src/api/app.py` | FastAPI 앱 + lifespan + 3개 엔드포인트 |
| `src/api/__init__.py` | 패키지 진입점 |
| `tests/test_api/test_app.py` | API 통합/유닛 테스트 4종 |
| `pyproject.toml` | fastapi, uvicorn, httpx 의존성 추가 |

---

## 3. 핵심 기능 구현 내용

### 3.1 Pydantic 스키마 (`schemas.py`)

| 모델 | 필드 | 용도 |
|------|------|------|
| `PredictRequest` | batch_id + 10 피처 (`extra="forbid"`) | 단일 예측 요청 |
| `PredictResponse` | batch_id, predicted_f_value, pass_fail, confidence | 단일 예측 응답 |
| `BatchPredictRequest` | items: list[PredictRequest] | 배치 예측 요청 |
| `BatchPredictResponse` | results, total, n_pass, n_fail | 배치 예측 응답 |
| `HealthResponse` | status, model_loaded, model_path | 헬스체크 응답 |

### 3.2 FastAPI 앱 (`app.py`)

#### lifespan 모델 로드
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    model_path = Path(os.environ.get("MODEL_PATH", "models/best_model.joblib"))
    try:
        app.state.model = load_model(model_path)   # 성공 시 모델 저장
    except ModelNotFoundError:
        app.state.model = None                      # 실패 시 None (503 대비)
    yield
    app.state.model = None                          # 종료 시 정리
```

#### 엔드포인트 동작

| 엔드포인트 | 성공 | 모델 없음 | 필드 오류 |
|-----------|------|----------|---------|
| `GET /health` | 200 | 200 (model_loaded=false) | — |
| `POST /predict` | 200 | 503 | 422 |
| `POST /predict/batch` | 200 | 503 | 422 |

#### 환경변수

| 변수 | 기본값 | 용도 |
|------|--------|------|
| `MODEL_PATH` | `models/best_model.joblib` | 로드할 모델 경로 |
| `F0_THRESHOLD` | `6.0` | 합격 기준 F₀ |

### 3.3 실행 방법

```bash
# 개발 서버 실행
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000

# 모델 경로 지정
MODEL_PATH=models/best_model.joblib uvicorn src.api.app:app --reload
```

### 3.4 API 사용 예시

```bash
# 단일 예측
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"batch_id":"B-001","max_temperature":122.0,"min_temperature":25.0,
       "mean_hold_temperature":121.5,"std_hold_temperature":0.2,
       "mean_hold_pressure":202.0,"pressure_stability":0.3,
       "actual_hold_duration":35.0,"come_up_duration":20.0,
       "cooling_duration":15.0,"temp_overshoot":0.4}'

# 응답
{"batch_id":"B-001","predicted_f_value":7.82,"pass_fail":true,"confidence":"HIGH"}

# 헬스체크
curl http://localhost:8000/health
{"status":"ok","model_loaded":true,"model_path":"models/best_model.joblib"}
```

---

## 4. 테스트 결과

| 테스트 | 마크 | 검증 내용 | 결과 |
|--------|------|----------|------|
| `test_predict_returns_200_with_valid_features` | integration | 200 + 4개 필드 검증 | ✅ |
| `test_predict_returns_422_with_missing_feature` | unit | 필드 누락 시 422 | ✅ |
| `test_health_returns_model_loaded_true` | unit | model_loaded=True, status="ok" | ✅ |
| `test_predict_batch_returns_list_response` | integration | 2건 배치 + total/n_pass/n_fail | ✅ |
| **기존 45개** | — | 회귀 없음 | ✅ |
| **합계** | — | **49/49** | ✅ |

---

## 5. Gap 분석 결과 요약

**Match Rate 98%** — GAP 1건, 영향도 없음.

| ID | 내용 | 영향 |
|----|------|------|
| GAP-01 | Plan의 `pytest-asyncio` 의존성 명시 → 미설치 (동기 TestClient로 충분) | 없음 |

---

## 6. 설계 대비 개선 사항

- `TestClient` (동기) 채택 → `pytest-asyncio` 불필요, 테스트 코드 간결
- `sample_payload` fixture를 `FEATURE_COLS` 기반으로 동적 생성 → 피처 변경에도 자동 대응

---

## 7. 다음 단계

| 옵션 | 명령 |
|------|------|
| 전체 파이프라인 통합 테스트 | `/pdca plan 통합-테스트` |
| 모델 드리프트 모니터링 | `/pdca plan 모니터링` |
| Docker 컨테이너화 | `/pdca plan 배포-컨테이너` |

---

**PDCA Status**: Plan ✅ → Design ✅ → Do ✅ → Check ✅ (98%) → Report ✅
