# [Plan] 추론 API

> PDCA Phase: Plan | Feature: 추론-API | Created: 2026-06-11
> Pipeline Phase: 7 (Inference API)
> Previous Feature: 모델-평가-및-배포 (완료, 97%)

---

## 1. 목적

학습된 모델(`best_model.joblib`)을 HTTP API로 서빙.

- **실시간 예측**: 단일 배치 피처 → F₀ 예측 + 합격/불합격 판정
- **배치 예측**: 복수 배치 리스트 → 예측 결과 리스트
- **모델 상태 확인**: 로드된 모델 정보 + 헬스체크
- **표준 인터페이스**: JSON in/out, 구조화 로그, HTTP 상태코드

---

## 2. 입력 / 출력

| 항목 | 내용 |
|------|------|
| **입력** | `models/best_model.joblib` (또는 지정 경로) |
| **서빙** | `src/api/app.py` (FastAPI) |
| **엔드포인트** | `POST /predict`, `POST /predict/batch`, `GET /health` |
| **테스트** | `tests/test_api/test_app.py` |

---

## 3. 요구사항

### 3.1 기능 요구사항

| ID | 요구사항 | 우선순위 |
|----|---------|---------|
| FR-01 | `POST /predict` — 단일 배치 피처 JSON → PredictResponse | P0 |
| FR-02 | `POST /predict/batch` — 복수 배치 리스트 → BatchPredictResponse | P0 |
| FR-03 | `GET /health` — 모델 로드 상태 + 버전 반환 | P0 |
| FR-04 | Pydantic 입력 검증 — 10개 피처 필드 타입/범위 검증 | P0 |
| FR-05 | 앱 시작 시 모델 자동 로드 (lifespan 이벤트) | P0 |
| FR-06 | `uvicorn` CLI 실행 지원 | P1 |

### 3.2 비기능 요구사항

| ID | 요구사항 |
|----|---------|
| NFR-01 | 요청마다 structlog JSON 로그 출력 |
| NFR-02 | 모델 미로드 시 503 응답 |
| NFR-03 | 입력 검증 실패 시 422 (FastAPI 기본) |

---

## 4. 기술 스택

| 라이브러리 | 버전 | 용도 |
|-----------|------|------|
| fastapi | ≥0.111 | REST API 프레임워크 |
| uvicorn | ≥0.29 | ASGI 서버 |
| httpx | ≥0.27 | 테스트 클라이언트 |
| pytest-asyncio | ≥0.23 | 비동기 테스트 |

---

## 5. 모듈 구성 (예상)

```
src/api/
  __init__.py
  app.py          # FastAPI 앱 + lifespan + 라우터
  schemas.py      # PredictRequest, PredictResponse, BatchPredictResponse
tests/test_api/
  __init__.py
  test_app.py     # 4개 케이스
```

---

## 6. API 스펙 (예상)

### POST /predict
```json
// Request
{
  "batch_id": "BATCH-001",
  "max_temperature": 122.0,
  "min_temperature": 25.0,
  "mean_hold_temperature": 121.5,
  ...
}

// Response 200
{
  "batch_id": "BATCH-001",
  "predicted_f_value": 7.82,
  "pass_fail": true,
  "confidence": "HIGH"
}
```

### GET /health
```json
{
  "status": "ok",
  "model_loaded": true,
  "model_path": "models/best_model.joblib"
}
```

---

## 7. 성공 기준

| 기준 | 목표 |
|------|------|
| 테스트 통과 | 4개 신규 + 45개 기존 = 49/49 |
| POST /predict | 200 + PredictResponse 반환 |
| GET /health | 200 + model_loaded=true |
| 모델 미로드 | 503 반환 |

---

## 8. 의존성 추가

```toml
# pyproject.toml에 추가
"fastapi>=0.111",
"uvicorn>=0.29",
"httpx>=0.27",
"pytest-asyncio>=0.23",
```

---

## 9. PDCA 다음 단계

```
/pdca design 추론-API
```

---

*PDCA Status: Plan ⏳ → Design ⏳ → Do ⏳ → Check ⏳ → Act ⏳*
