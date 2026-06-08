from dataclasses import dataclass, field
from typing import Dict, List, Optional
from app.config import PLATFORM_FEE_BPS, BONDING_STEEPNESS, MIN_RAISE_SOL, MAX_RAISE_SOL
from app.utils import get_logger, new_id, utcnow_iso, bps

log = get_logger(__name__)


@dataclass
class Contribution:
    id: str
    project_id: str
    contributor: str
    sol_amount: float
    tokens_allocated: float
    timestamp: str
    refunded: bool = False


@dataclass
class Project:
    id: str
    name: str
    symbol: str
    description: str
    raise_target: float
    base_price: float
    status: str = "pending"
    tokens_sold: float = 0.0
    sol_raised: float = 0.0
    created_at: str = field(default_factory=utcnow_iso)
    funded_at: Optional[str] = None
    score: Optional[float] = None


class LaunchEngine:
    def __init__(self, steepness: float = BONDING_STEEPNESS,
                 min_raise: float = MIN_RAISE_SOL, max_raise: float = MAX_RAISE_SOL):
        self._projects: Dict[str, Project] = {}
        self._contributions: Dict[str, Contribution] = {}
        self._slope = steepness
        self._min_raise = min_raise
        self._max_raise = max_raise
        log.info("LaunchEngine initialized")

    def spot_price(self, project_id: str) -> float:
        p = self._get(project_id)
        return p.base_price + self._slope * p.tokens_sold

    def _curve_cost(self, base: float, sold: float, n: float) -> float:
        """Linear bonding curve integral: cost to buy n tokens when `sold` already sold."""
        return base * n + self._slope * n * (2 * sold + n) / 2

    def _tokens_for_sol(self, project_id: str, sol: float) -> float:
        """Binary search: tokens purchasable for `sol` at current curve position."""
        p = self._get(project_id)
        lo, hi = 0.0, sol / max(p.base_price, 1e-12) * 2
        for _ in range(60):
            mid = (lo + hi) / 2
            if self._curve_cost(p.base_price, p.tokens_sold, mid) < sol:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def create(self, name: str, symbol: str, description: str,
               raise_target: float, base_price: float) -> Project:
        if not (self._min_raise <= raise_target <= self._max_raise):
            raise ValueError(f"raise_target must be {self._min_raise}–{self._max_raise} SOL")
        if base_price <= 0:
            raise ValueError("base_price must be > 0")
        p = Project(
            id=new_id(), name=name, symbol=symbol.upper(),
            description=description, raise_target=raise_target, base_price=base_price,
        )
        self._projects[p.id] = p
        log.info("Project created: %s (%s)", p.name, p.id)
        return p

    def activate(self, project_id: str) -> Project:
        p = self._get(project_id)
        if p.status != "pending":
            raise ValueError("Only pending projects can be activated")
        p.status = "active"
        return p

    def contribute(self, project_id: str, contributor: str, sol_amount: float) -> Contribution:
        p = self._get(project_id)
        if p.status != "active":
            raise ValueError("Project not active")
        if sol_amount <= 0:
            raise ValueError("sol_amount must be > 0")
        fee = bps(sol_amount, PLATFORM_FEE_BPS)
        net_sol = sol_amount - fee
        tokens = self._tokens_for_sol(project_id, sol_amount)
        c = Contribution(
            id=new_id(), project_id=project_id, contributor=contributor,
            sol_amount=sol_amount, tokens_allocated=tokens, timestamp=utcnow_iso(),
        )
        self._contributions[c.id] = c
        p.tokens_sold += tokens
        p.sol_raised += net_sol
        log.info("Contribution: %.4f SOL → %.4f tokens (project %s)", sol_amount, tokens, project_id)
        if p.sol_raised >= p.raise_target:
            self._finalize(p, success=True)
        return c

    def _finalize(self, p: Project, success: bool) -> None:
        p.status = "funded" if success else "failed"
        if success:
            p.funded_at = utcnow_iso()
        log.info("Project %s finalized: %s", p.id, p.status)

    def finalize(self, project_id: str) -> Project:
        p = self._get(project_id)
        if p.status != "active":
            raise ValueError("Only active projects can be finalized")
        success = p.sol_raised >= p.raise_target
        self._finalize(p, success)
        if not success:
            for c in self._contributions.values():
                if c.project_id == project_id:
                    c.refunded = True
        return p

    def distribute(self, project_id: str) -> dict:
        p = self._get(project_id)
        if p.status != "funded":
            raise ValueError("Only funded projects can distribute")
        p.status = "distributed"
        contribs = [c for c in self._contributions.values() if c.project_id == project_id]
        return {
            "project_id": project_id,
            "total_tokens": p.tokens_sold,
            "total_sol": p.sol_raised,
            "contributors": len(contribs),
        }

    def _get(self, project_id: str) -> Project:
        p = self._projects.get(project_id)
        if not p:
            raise KeyError(f"Project not found: {project_id}")
        return p

    def list_projects(self) -> List[Project]:
        return list(self._projects.values())

    def get_project(self, project_id: str) -> Project:
        return self._get(project_id)

    def contributions_for(self, project_id: str) -> List[Contribution]:
        return [c for c in self._contributions.values() if c.project_id == project_id]

    def clear(self) -> None:
        self._projects.clear()
        self._contributions.clear()
