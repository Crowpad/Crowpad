import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import pytest
from app.services.vesting import VestingEngine

DAY = 86400


@pytest.fixture
def engine():
    e = VestingEngine()
    yield e
    e.clear()


@pytest.fixture
def schedule(engine):
    return engine.create_schedule(
        project_id="proj1", beneficiary="wallet1",
        total_tokens=1000.0, cliff_days=30, linear_days=180,
        start_ts=0.0,
    )


def test_create_schedule(schedule):
    assert schedule.total_tokens == 1000.0
    assert schedule.claimed == 0.0


def test_before_cliff_nothing_vested(engine, schedule):
    assert engine.vested_at(schedule.id, 10 * DAY) == 0.0


def test_at_cliff_zero_vested(engine, schedule):
    assert engine.vested_at(schedule.id, 30 * DAY) == 0.0


def test_halfway_through_linear(engine, schedule):
    ts = (30 + 90) * DAY
    assert abs(engine.vested_at(schedule.id, ts) - 500.0) < 1e-6


def test_fully_vested_after_linear(engine, schedule):
    ts = (30 + 180 + 10) * DAY
    assert engine.vested_at(schedule.id, ts) == 1000.0


def test_claim_half(engine, schedule):
    ts = (30 + 90) * DAY
    claimed = engine.claim(schedule.id, ts)
    assert abs(claimed - 500.0) < 1e-6
    assert abs(schedule.claimed - 500.0) < 1e-6


def test_claim_twice_sums_to_total(engine, schedule):
    ts1 = (30 + 90) * DAY
    ts2 = (30 + 180) * DAY
    first = engine.claim(schedule.id, ts1)
    second = engine.claim(schedule.id, ts2)
    assert abs(first + second - 1000.0) < 1e-6


def test_claim_nothing_before_cliff_raises(engine, schedule):
    with pytest.raises(ValueError):
        engine.claim(schedule.id, 10 * DAY)


def test_claimable_zero_after_full_claim(engine, schedule):
    ts = (30 + 180) * DAY
    engine.claim(schedule.id, ts)
    assert engine.claimable(schedule.id, ts) == 0.0


def test_list_for_beneficiary(engine):
    engine.create_schedule("p1", "walletA", 100.0, 0, 30, 0.0)
    engine.create_schedule("p1", "walletA", 200.0, 0, 60, 0.0)
    engine.create_schedule("p1", "walletB", 300.0, 0, 90, 0.0)
    assert len(engine.list_for("walletA")) == 2
    assert len(engine.list_for("walletB")) == 1


def test_invalid_zero_tokens(engine):
    with pytest.raises(ValueError):
        engine.create_schedule("p1", "w1", 0.0, 30, 180, 0.0)
