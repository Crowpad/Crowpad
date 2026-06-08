import json
import requests
from app.config import ANTHROPIC_API_KEY
from app.utils import get_logger

log = get_logger(__name__)

_SYSTEM = (
    "You are a Solana launchpad due-diligence analyst. "
    "Given a project description, return ONLY valid JSON with keys: "
    "team_score (0-25), product_score (0-25), tokenomics_score (0-25), "
    "risk_score (0-25, higher = lower risk), summary (one sentence), "
    "recommendation ('invest'|'watch'|'pass')."
)


def analyze_project(description: str) -> dict:
    if not ANTHROPIC_API_KEY:
        return _mock_analysis(description)
    try:
        resp = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-haiku-4-5-20251001",
                "max_tokens": 256,
                "system": _SYSTEM,
                "messages": [{"role": "user", "content": description}],
            },
            timeout=15,
        )
        data = json.loads(resp.json()["content"][0]["text"])
        data["total_score"] = sum(
            data.get(k, 0) for k in ("team_score", "product_score", "tokenomics_score", "risk_score")
        )
        return data
    except Exception as exc:
        log.warning("Agent error: %s — using mock", exc)
        return _mock_analysis(description)


def _mock_analysis(description: str) -> dict:
    score = min(18 + len(description.split()) // 10, 22)
    return {
        "team_score": score,
        "product_score": score,
        "tokenomics_score": score - 2,
        "risk_score": score - 2,
        "total_score": score * 4 - 4,
        "summary": "Auto-scored: no API key configured.",
        "recommendation": "watch",
    }
