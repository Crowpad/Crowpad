import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import pytest
from app.services.launch import LaunchEngine


@pytest.fixture
def engine():
    e = LaunchEngine(steepness=0.0001, min_raise=10.0, max_raise=10000.0)
    yield e
    e.clear()


def _proj(e, raise_target=100.0, base_price=0.01):
    return e.create("CrowTest", "CRT", "Test project", raise_target, base_price)


def test_create_project(engine):
    p = _proj(engine)
    assert p.status == "pending"
    assert p.symbol == "CRT"
    assert p.tokens_sold == 0.0
    assert p.sol_raised == 0.0


def test_activate_changes_status(engine):
    p = _proj(engine)
    p2 = engine.activate(p.id)
    assert p2.status == "active"


def test_cannot_activate_twice(engine):
    p = _proj(engine)
    engine.activate(p.id)
    with pytest.raises(ValueError):
        engine.activate(p.id)


def test_contribute_allocates_tokens(engine):
    p = _proj(engine)
    engine.activate(p.id)
    c = engine.contribute(p.id, "wallet1", 1.0)
    assert c.tokens_allocated > 0
    assert c.sol_amount == 1.0
    assert not c.refunded


def test_bonding_curve_price_increases(engine):
    p = _proj(engine)
    engine.activate(p.id)
    price_before = engine.spot_price(p.id)
    engine.contribute(p.id, "wallet1", 10.0)
    price_after = engine.spot_price(p.id)
    assert price_after > price_before


def test_second_contribution_gets_fewer_tokens(engine):
    p = _proj(engine)
    engine.activate(p.id)
    c1 = engine.contribute(p.id, "wallet1", 1.0)
    c2 = engine.contribute(p.id, "wallet2", 1.0)
    assert c2.tokens_allocated < c1.tokens_allocated


def test_auto_finalize_on_target(engine):
    p = _proj(engine, raise_target=10.0, base_price=0.001)
    engine.activate(p.id)
    engine.contribute(p.id, "wallet1", 20.0)
    assert engine.get_project(p.id).status == "funded"


def test_manual_finalize_failed(engine):
    p = _proj(engine, raise_target=10000.0)
    engine.activate(p.id)
    engine.contribute(p.id, "wallet1", 1.0)
    p2 = engine.finalize(p.id)
    assert p2.status == "failed"


def test_failed_contributions_marked_refunded(engine):
    p = _proj(engine, raise_target=10000.0)
    engine.activate(p.id)
    engine.contribute(p.id, "wallet1", 1.0)
    engine.finalize(p.id)
    assert all(c.refunded for c in engine.contributions_for(p.id))


def test_distribute_after_funded(engine):
    p = _proj(engine, raise_target=10.0, base_price=0.001)
    engine.activate(p.id)
    engine.contribute(p.id, "wallet1", 20.0)
    result = engine.distribute(p.id)
    assert result["contributors"] == 1
    assert engine.get_project(p.id).status == "distributed"


def test_invalid_raise_too_low(engine):
    with pytest.raises(ValueError):
        engine.create("Bad", "BAD", "desc", 5.0, 0.01)


def test_list_projects(engine):
    _proj(engine)
    _proj(engine)
    assert len(engine.list_projects()) == 2
