import os

MIN_RAISE_SOL = float(os.getenv("MIN_RAISE_SOL", "10"))
MAX_RAISE_SOL = float(os.getenv("MAX_RAISE_SOL", "10000"))
PLATFORM_FEE_BPS = int(os.getenv("PLATFORM_FEE_BPS", "200"))
BONDING_STEEPNESS = float(os.getenv("BONDING_STEEPNESS", "0.0001"))
CLIFF_DAYS_DEFAULT = int(os.getenv("CLIFF_DAYS_DEFAULT", "30"))
LINEAR_DAYS_DEFAULT = int(os.getenv("LINEAR_DAYS_DEFAULT", "180"))
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
