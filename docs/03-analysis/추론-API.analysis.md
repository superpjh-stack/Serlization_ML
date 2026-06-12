# [Check] 추론 API Gap 분석

> PDCA Phase: Check | Feature: 추론-API | Analyzed: 2026-06-11
> Match Rate: **98%** | Tests: 49/49 통과

---

## 1. 분석 요약

| 항목 | 설계 | 구현 | 상태 |
|------|------|------|------|
| PredictRequest 필드 | 11개 (batch_id + 10 피처) + extra="forbid" | 일치 | ✅ |
| PredictResponse 필드 | 4개 | 일치 | ✅ |
| BatchPredictRequest | items: list[PredictRequest] + extra="forbid" | 일치 | ✅ |
| BatchPredictResponse | results, total, n_pass, n_fail | 일치 | ✅ |
| HealthResponse | status, model_loaded, model_path | 일치 | ✅ |
| lifespan — MODEL_PATH 환경변수 | `os.environ.get("MODEL_PATH", ...)` | 일치 | ✅ |
| lifespan — ModelNotFoundError 처리 | model=None, warning 로그 | 일치 | ✅ |
| lifespan — 종료 시 model=None | `yield` 후 cleanup | 일치 | ✅ |
| GET /health — HealthResponse 반환 | status/model_loaded/model_path | 일치 | ✅ |
| POST /predict — 503 모델 미로드 | `HTTPException(503)` | 일치 | ✅ |
| POST /predict/batch — 503 모델 미로드 | `HTTPException(503)` | 일치 | ✅ |
| _confidence 헬퍼 | `abs(pred - threshold) > 2.0` | 일치 | ✅ |
| _predict_one 헬퍼 | `req.model_dump(exclude={"batch_id"})` | 일치 | ✅ |
| F0_THRESHOLD 환경변수 | 선택적 — F_VALUE_THRESHOLD 폴백 | 구현 완료 | ✅ |
| structlog 로깅 (NFR-01) | predict_complete, batch_predict_complete | 일치 | ✅ |
| 422 자동 처리 (NFR-03) | FastAPI 기본 동작 | 일치 | ✅ |
| 테스트 4종 + 마크 | unit/integration 혼합 | 일치 | ✅ |
| pytest-asyncio 의존성 | 계획에 명시 | 미추가 (불필요) | ⚠️ |

---

## 2. 충족된 항목

### 2.1 schemas.py — 완전 일치
- 5개 Pydantic 모델 모두 설계 스펙과 필드/타입 정확 일치 ✅
- `PredictRequest` / `BatchPredictRequest` — `ConfigDict(extra="forbid")` ✅
- `batch_id: str = ""` 기본값 (선택적 필드) ✅

### 2.2 app.py — 완전 일치
- `lifespan` 패턴 — `@asynccontextmanager` + `app.state.model` ✅
- 3개 엔드포인트 (`/health`, `/predict`, `/predict/batch`) ✅
- `MODEL_PATH` / `F0_THRESHOLD` 환경변수 지원 ✅
- 503 / 422 HTTP 상태코드 설계 일치 ✅
- structlog `predict_complete`, `batch_predict_complete`, `model_loaded`, `model_not_found` 로깅 ✅

### 2.3 test_app.py — 완전 일치
- `client` fixture — `monkeypatch.setenv("MODEL_PATH", ...)` + `TestClient` context manager ✅
- `sample_payload` fixture — FEATURE_COLS 기반 동적 생성 ✅
- 4개 테스트 케이스 + 마크 일치 ✅
- `pytest-asyncio` 사용 안 함 (동기 TestClient로 충분, 설계에서 예고) ✅

---

## 3. Gap 목록

### GAP-01 ⚠️ pytest-asyncio 의존성 — 계획 vs 구현 불일치
- **Plan 명시**: `pytest-asyncio>=0.23` (FR 목록)
- **실제 구현**: `starlette.testclient.TestClient` 동기 방식 사용 → 설치 불필요
- **영향**: 없음 — Design 단계에서 "pytest-asyncio 불필요"로 정정 완료. 동기 TestClient가 더 간결하고 안정적

---

## 4. Match Rate 산출

| 카테고리 | 항목 수 | 충족 | 비율 |
|----------|---------|------|------|
| Pydantic 스키마 (5종) | 10 | 10 | 100% |
| API 엔드포인트 (3종) | 6 | 6 | 100% |
| lifespan / 상태 관리 | 4 | 4 | 100% |
| 환경변수 지원 | 2 | 2 | 100% |
| HTTP 상태코드 | 3 | 3 | 100% |
| 로깅 포인트 | 4 | 4 | 100% |
| 테스트 케이스 | 4 | 4 | 100% |
| 의존성 명세 | 4 | 3 | 75% |
| **전체** | **37** | **36** | **~98%** |

---

## 5. 검증 기준 달성 여부

| 검증 기준 | 결과 |
|----------|------|
| 모듈 import 에러 없음 | ✅ |
| POST /predict → 200 + PredictResponse | ✅ |
| POST /predict/batch → 200 + BatchPredictResponse | ✅ |
| GET /health → 200 + model_loaded=true | ✅ |
| 422 — 필드 누락 시 자동 반환 | ✅ |
| 503 — 모델 미로드 시 반환 (lifespan 처리) | ✅ |
| pytest 49/49 통과 | ✅ |
| structlog JSON 로깅 | ✅ |

---

## 6. 결론

**Match Rate 98% — Report 단계로 진행 가능**

GAP-01은 Plan → Design 단계에서 이미 정정된 내용. 구현이 설계보다 더 나은 방향으로 진화. 49개 테스트 전체 통과, 모든 엔드포인트 정상 동작.

```
다음 단계: /pdca report 추론-API
```

---

*PDCA Status: Plan ✅ → Design ✅ → Do ✅ → Check ✅ (98%) → Act ⏭️ → Report ⏳*
