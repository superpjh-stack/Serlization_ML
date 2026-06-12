# 레토르트 멸균 최적화 ML

> AmorePacific × 두손푸드 스마트공장 AI 프로젝트  
> 레토르트 멸균 공정 파라미터를 ML로 최적화하여 품질 일관성을 높이고 에너지를 절감합니다.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Framework](https://img.shields.io/badge/Framework-scikit--learn%20%7C%20XGBoost-orange)
![API](https://img.shields.io/badge/API-FastAPI-green)
![Tests](https://img.shields.io/badge/Tests-54%2F54-brightgreen)

---

## 빠른 시작 (3단계)

```bash
# 1. 설치
pip install -e ".[dev]"

# 2. 모델 훈련
make train PARQUET=data/features.parquet

# 3. API 서버 실행
make serve
# → http://localhost:8000
```

---

## 사전 요구사항

- Python 3.11 이상
- pip 23.0 이상

주요 의존성은 `pyproject.toml`에 명시되어 있으며 `pip install -e .`으로 자동 설치됩니다.

---

## 설치

```bash
# 1. 저장소 복제
git clone <repo-url>
cd "03 Sterilization ML"

# 2. 의존성 설치 (개발 도구 포함)
pip install -e ".[dev]"

# 3. 환경변수 설정
cp .env.example .env
# .env 파일을 열어 MODEL_PATH, F0_THRESHOLD 등 수정
```

---

## 데이터 준비

`data/raw/` 디렉토리에 CSV 파일을 배치합니다.

### 필수 컬럼

| 컬럼 | 타입 | 설명 |
|------|------|------|
| `batch_id` | str | 배치 식별자 |
| `temperature` | float | 레토르트 내부 온도 (°C, 100–135) |
| `pressure` | float | 압력 (kPa, 100–300) |
| `time` | float | 처리 시간 (분, 0–120) |
| `f_value` | float | 실측 F₀ 값 (레이블) |

샘플 데이터: `data/raw/sample/` 참조

---

## 모델 훈련

```bash
# 기본 훈련 (Linear Regression + Random Forest + XGBoost)
make train PARQUET=data/features.parquet

# GridSearchCV 최적화 (best_model.joblib 저장)
make train-opt PARQUET=data/features.parquet

# 직접 CLI 사용
python scripts/train.py --parquet data/features.parquet --output-dir models/
python scripts/train.py --parquet data/features.parquet --output-dir models/ --optimize
```

훈련된 모델은 `models/` 디렉토리에 `.joblib` 형식으로 저장됩니다.

---

## 배치 예측

```bash
# 기본 예측 (CSV 출력)
make predict PARQUET=data/features.parquet MODEL=models/best_model.joblib

# 출력 경로 지정
make predict PARQUET=data/features.parquet MODEL=models/best_model.joblib OUTPUT=data/predictions/result.csv

# 직접 CLI 사용
python scripts/predict.py \
  --parquet data/features.parquet \
  --model models/best_model.joblib \
  --output data/predictions/predictions.csv \
  --threshold 8.0
```

출력 CSV 컬럼: `batch_id`, `predicted_f_value`, `pass_fail`, `confidence`

### entry point 사용 (설치 후)

```bash
sterilization-train   --parquet data/features.parquet --output-dir models/
sterilization-predict --parquet data/features.parquet --model models/best_model.joblib
```

---

## API 서버

```bash
# 개발 모드 (자동 리로드)
make serve

# 운영 모드 (worker 2개)
make serve-prod

# 포트 변경
make serve API_PORT=9000
```

서버 실행 후 → **http://localhost:8000**

### 엔드포인트

| Method | Path | 설명 |
|--------|------|------|
| GET | `/health` | 헬스 체크 |
| POST | `/predict` | 단건 F₀ 예측 |
| POST | `/predict/batch` | 배치 F₀ 예측 |

### 요청 예시

```bash
# 헬스 체크
curl http://localhost:8000/health

# 단건 예측
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"temperature": 121.0, "pressure": 200.0, "time": 30.0}'
```

API 문서: **http://localhost:8000/docs** (Swagger UI)

---

## 테스트

```bash
# 전체 테스트 (54개)
make test

# E2E 테스트만
make test-e2e

# 커버리지 포함
pytest --cov=src --tb=short -q
```

---

## 환경변수

`.env.example`을 복사하여 `.env`로 설정합니다.

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `MODEL_PATH` | `models/best_model.joblib` | API 서버가 로드할 모델 경로 |
| `F0_THRESHOLD` | `8.0` | F₀ 합격 판정 임계값 |
| `API_HOST` | `0.0.0.0` | uvicorn 바인드 주소 |
| `API_PORT` | `8000` | uvicorn 포트 |
| `LOG_LEVEL` | `INFO` | 로그 레벨 (DEBUG/INFO/WARNING/ERROR) |

---

## 프로젝트 구조

```
03 Sterilization ML/
├── src/
│   ├── schemas/          # Pydantic v2 데이터 스키마
│   ├── validators/       # 비즈니스 규칙 검증
│   ├── pipelines/        # 데이터 수집 → 피처 엔지니어링
│   ├── models/           # 훈련 / 평가 / 예측 / 최적화
│   └── api/              # FastAPI 추론 서버
├── scripts/
│   ├── train.py          # 모델 훈련 CLI
│   └── predict.py        # 배치 예측 CLI
├── tests/
│   ├── test_schemas/
│   ├── test_pipelines/
│   ├── test_models/
│   ├── test_api/
│   └── test_integration/ # E2E 테스트
├── data/
│   ├── raw/              # 원시 CSV 데이터
│   └── predictions/      # 예측 결과 출력
├── models/               # 훈련된 모델 저장 (.joblib)
├── docs/                 # PDCA 문서
├── pyproject.toml        # 프로젝트 설정 및 의존성
├── Makefile              # 공통 명령 단축키
├── ruff.toml             # 린터/포매터 설정
├── .env.example          # 환경변수 템플릿
└── Dockerfile            # FastAPI 컨테이너화
```

---

## 라이선스

AmorePacific Internal — 외부 배포 금지
