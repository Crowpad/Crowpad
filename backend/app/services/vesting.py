from dataclasses import dataclass
from typing import Dict, List
from app.utils import get_logger, new_id

log = get_logger(__name__)


@dataclass
class VestingSchedule:
    id: str
    project_id: str
    beneficiary: str
    total_tokens: float
    cliff_days: int
    linear_days: int
    start_ts: float
    claimed: float = 0.0


class VestingEngine:
    def __init__(self):
        self._schedules: Dict[str, VestingSchedule] = {}

    def create_schedule(self, project_id: str, beneficiary: str, total_tokens: float,
                        cliff_days: int, linear_days: int, start_ts: float) -> VestingSchedule:
        if total_tokens <= 0:
            raise ValueError("total_tokens must be > 0")
        if cliff_days < 0 or linear_days <= 0:
            raise ValueError("invalid vesting params")
        s = VestingSchedule(
            id=new_id(), project_id=project_id, beneficiary=beneficiary,
            total_tokens=total_tokens, cliff_days=cliff_days,
            linear_days=linear_days, start_ts=start_ts,
        )
        self._schedules[s.id] = s
        log.info("Vesting schedule created: %s (%.2f tokens)", s.id, total_tokens)
        return s

    def vested_at(self, schedule_id: str, current_ts: float) -> float:
        s = self._get(schedule_id)
        elapsed_days = (current_ts - s.start_ts) / 86400
        if elapsed_days < s.cliff_days:
            return 0.0
        ratio = min((elapsed_days - s.cliff_days) / s.linear_days, 1.0)
        return s.total_tokens * ratio

    def claimable(self, schedule_id: str, current_ts: float) -> float:
        return max(self.vested_at(schedule_id, current_ts) - self._get(schedule_id).claimed, 0.0)

    def claim(self, schedule_id: str, current_ts: float) -> float:
        s = self._get(schedule_id)
        amount = self.claimable(schedule_id, current_ts)
        if amount <= 0:
            raise ValueError("Nothing to claim")
        s.claimed += amount
        log.info("Claimed %.4f tokens from schedule %s", amount, schedule_id)
        return amount

    def _get(self, schedule_id: str) -> VestingSchedule:
        s = self._schedules.get(schedule_id)
        if not s:
            raise KeyError(f"Schedule not found: {schedule_id}")
        return s

    def list_for(self, beneficiary: str) -> List[VestingSchedule]:
        return [s for s in self._schedules.values() if s.beneficiary == beneficiary]

    def clear(self) -> None:
        self._schedules.clear()
