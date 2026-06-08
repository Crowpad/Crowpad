import logging
import uuid
from datetime import datetime, timezone


def get_logger(name: str) -> logging.Logger:
    log = logging.getLogger(name)
    if not log.handlers:
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
        log.addHandler(h)
    log.setLevel(logging.INFO)
    return log


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id() -> str:
    return uuid.uuid4().hex[:12]


def bps(amount: float, basis_points: int) -> float:
    return amount * basis_points / 10_000


def safe_div(a: float, b: float, default: float = 0.0) -> float:
    return a / b if b else default
