
import logging
import re

from app.core.config import settings


class SensitiveDataFilter(logging.Filter):
    PATTERNS = [
        re.compile(
            r"(?i)(password|token|secret|api[_-]?key)"
            r"\s*[:=]\s*\S+"
        ),
        re.compile(
            r"(?i)bearer\s+\S+"
        ),
    ]

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()

        for pattern in self.PATTERNS:
            message = pattern.sub("[REDACTED]", message)

        record.msg = message
        record.args = ()
        return True


def configure_logging() -> None:
    handler = logging.StreamHandler()
    handler.addFilter(SensitiveDataFilter())

    logging.basicConfig(
        level=settings.LOG_LEVEL.upper(),
        handlers=[handler],
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
        force=True,
    )


logger = logging.getLogger("winterwise")
