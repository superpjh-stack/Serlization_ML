from __future__ import annotations

import logging
import sys
from typing import Any

import structlog


def configure_logging(
    level: str = "INFO",
    json_output: bool = True,
    service_name: str = "sterilization-ml",
) -> None:
    """구조화 로그 전역 설정. 애플리케이션 진입점에서 1회 호출."""
    shared_processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.add_log_level,
    ]

    if json_output:
        renderer: Any = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer()

    structlog.configure(
        processors=[*shared_processors, renderer],
        wrapper_class=structlog.make_filtering_bound_logger(logging.getLevelName(level.upper())),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(sys.stdout),
        cache_logger_on_first_use=True,
    )

    # stdlib logging을 structlog으로 라우팅 (서드파티 라이브러리 로그 처리)
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.getLevelName(level.upper()),
    )
    _ = service_name  # 향후 서비스 식별자로 활용 예정


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """모듈별 로거 반환."""
    return structlog.get_logger(name)


def bind_batch_context(batch_id: str, product_code: str | None = None) -> None:
    """배치 처리 컨텍스트를 현재 스레드에 바인딩. 배치 처리 시작 시 호출."""
    extras: dict[str, Any] = {}
    if product_code is not None:
        extras["product_code"] = product_code
    structlog.contextvars.bind_contextvars(batch_id=batch_id, **extras)


def clear_batch_context() -> None:
    """배치 처리 완료 후 컨텍스트 초기화."""
    structlog.contextvars.clear_contextvars()
