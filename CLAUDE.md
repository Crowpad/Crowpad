# Crowpad

Solana token launchpad protocol with bonding curve fundraising, vesting schedules, and an LLM project analysis agent.

## Architecture

```
backend/app/
  config.py          — env-driven constants
  utils.py           — logger, new_id, bps, utcnow_iso
  api.py             — single Flask blueprint (/api/*)
  services/
    launch.py        — LaunchEngine: bonding curve, lifecycle, contributions
    vesting.py       — VestingEngine: cliff + linear unlock
    agent.py         — AI project analyzer (Claude Haiku)
    registry.py      — module-level singletons
frontend/src/
  App.vue            — router shell
  components/
    LaunchList.vue   — project grid + create form
    LaunchDetail.vue — contribute, agent analysis, contributor table
```

## Key mechanics

- **Bonding curve**: linear — `price = base_price + slope × tokens_sold`
- **Cost integral**: `base×n + slope×n×(2×sold + n)/2` (binary search for tokens_for_sol)
- **Platform fee**: 2% BPS on contributions
- **Vesting**: cliff (days) + linear unlock (days); `claimable = vested − claimed`
- **Agent**: Claude Haiku → JSON scores (team/product/tokenomics/risk 0–25 each)

## Run

```bash
cd backend && pip install -r requirements.txt && python run.py
cd frontend && npm install && npm run dev
pytest tests/ -v
```

## Env

```
ANTHROPIC_API_KEY=...   # optional — mock used if absent
MIN_RAISE_SOL=10
MAX_RAISE_SOL=10000
PLATFORM_FEE_BPS=200
BONDING_STEEPNESS=0.0001
```
