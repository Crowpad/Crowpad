<img width="1259" height="707" alt="image" src="https://github.com/user-attachments/assets/64d321fd-e9bc-482b-88fc-4376d0dd69d4" />


**Token launchpad protocol on Solana** — bonding curve fundraising, vesting schedules, and an AI due-diligence agent.

## Features

- **Bonding curve IDO** — price increases as tokens are sold; cost calculated via linear curve integral
- **Full launch lifecycle** — `pending → active → funded/failed → distributed`
- **Vesting engine** — configurable cliff + linear unlock per beneficiary
- **Platform fee** — 2% taken on contributions
- **AI analyzer** — Claude Haiku scores each project: team, product, tokenomics, risk (0–100)
- **Vue 3 + Vite UI** — project grid, live spot price, contribution form, contributor table
- **CI/CD** — GitHub Actions for pytest + Vite build
- **Docker** — single-command deployment

## Quick Start

```bash
# Backend
cd backend
pip install -r requirements.txt
cp .env.example .env   # set ANTHROPIC_API_KEY (optional)
python run.py           # → http://localhost:5001

# Frontend (new terminal)
cd frontend
npm install
npm run dev             # → http://localhost:3000

# Tests
pytest tests/ -v
```

## Docker

```bash
docker compose up --build
```

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/projects` | List all projects |
| POST | `/api/projects` | Create project |
| POST | `/api/projects/:id/activate` | Activate launch |
| POST | `/api/projects/:id/contribute` | Contribute SOL |
| POST | `/api/projects/:id/finalize` | Finalize (success/fail) |
| POST | `/api/projects/:id/distribute` | Distribute tokens |
| GET | `/api/projects/:id/price` | Current spot price |
| POST | `/api/vesting` | Create vesting schedule |
| GET | `/api/vesting/:id?ts=<epoch>` | Get claimable amount |
| POST | `/api/vesting/:id/claim` | Claim vested tokens |
| POST | `/api/agent/analyze` | AI project analysis |

## License

MIT
