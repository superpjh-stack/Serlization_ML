FROM python:3.11-slim

WORKDIR /app

# 의존성 레이어 (소스 변경 시 캐시 재사용)
COPY pyproject.toml .
COPY scripts/__init__.py scripts/
RUN pip install --no-cache-dir -e .

# 소스 레이어
COPY src/ ./src/
COPY scripts/ ./scripts/

# 비루트 실행
RUN useradd -m appuser && chown -R appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "src.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
