# 레토르트 멸균 최적화 ML — 공통 명령 단축키
# 사용법: make <target>  |  변수 오버라이드: make train PARQUET=data/my.parquet

PARQUET  ?= data/features.parquet
MODEL    ?= models/best_model.joblib
OUTPUT   ?= data/predictions/predictions.csv
API_HOST ?= 0.0.0.0
API_PORT ?= 8000

.DEFAULT_GOAL := help

.PHONY: help install train train-opt predict serve serve-prod test test-e2e lint format clean

help: ## 사용 가능한 명령 목록 출력
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install: ## 의존성 설치 (개발 포함)
	pip install -e ".[dev]"

train: ## 전체 모델 훈련 (PARQUET 필요)
	python scripts/train.py --parquet $(PARQUET) --output-dir models/

train-opt: ## GridSearchCV 최적화 훈련 → models/best_model.joblib
	python scripts/train.py --parquet $(PARQUET) --output-dir models/ --optimize

predict: ## 배치 예측 → $(OUTPUT)
	python scripts/predict.py --parquet $(PARQUET) --model $(MODEL) --output $(OUTPUT)

serve: ## FastAPI 개발 서버 시작 (reload 활성)
	uvicorn src.api.app:app --host $(API_HOST) --port $(API_PORT) --reload

serve-prod: ## FastAPI 운영 서버 시작 (worker 2개)
	uvicorn src.api.app:app --host $(API_HOST) --port $(API_PORT) --workers 2

test: ## 전체 테스트 실행 (54개)
	pytest --tb=short -q

test-e2e: ## E2E 테스트만 실행
	pytest -m e2e --tb=short -q

lint: ## ruff 정적 분석
	ruff check src/ scripts/ tests/

format: ## ruff 코드 포맷
	ruff format src/ scripts/ tests/

clean: ## 캐시 및 임시 파일 정리
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
