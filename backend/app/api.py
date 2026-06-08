import time
from flask import Blueprint, request, jsonify
from app.services.registry import launch, vesting
from app.services.agent import analyze_project

api = Blueprint("api", __name__, url_prefix="/api")


def _proj(p):
    return {k: v for k, v in p.__dict__.items()}


def _contrib(c):
    return {k: v for k, v in c.__dict__.items()}


def _sched(s):
    return {k: v for k, v in s.__dict__.items()}


# --- projects ---

@api.get("/projects")
def list_projects():
    return jsonify([_proj(p) for p in launch.list_projects()])


@api.post("/projects")
def create_project():
    d = request.json
    p = launch.create(
        name=d["name"], symbol=d["symbol"],
        description=d.get("description", ""),
        raise_target=float(d["raise_target"]),
        base_price=float(d["base_price"]),
    )
    return jsonify(_proj(p)), 201


@api.get("/projects/<project_id>")
def get_project(project_id):
    return jsonify(_proj(launch.get_project(project_id)))


@api.post("/projects/<project_id>/activate")
def activate(project_id):
    return jsonify(_proj(launch.activate(project_id)))


@api.post("/projects/<project_id>/contribute")
def contribute(project_id):
    d = request.json
    c = launch.contribute(project_id, d["contributor"], float(d["sol_amount"]))
    return jsonify(_contrib(c)), 201


@api.post("/projects/<project_id>/finalize")
def finalize(project_id):
    return jsonify(_proj(launch.finalize(project_id)))


@api.post("/projects/<project_id>/distribute")
def distribute(project_id):
    return jsonify(launch.distribute(project_id))


@api.get("/projects/<project_id>/contributions")
def contributions(project_id):
    return jsonify([_contrib(c) for c in launch.contributions_for(project_id)])


@api.get("/projects/<project_id>/price")
def spot_price(project_id):
    return jsonify({"project_id": project_id, "spot_price_sol": launch.spot_price(project_id)})


# --- vesting ---

@api.post("/vesting")
def create_vesting():
    d = request.json
    s = vesting.create_schedule(
        project_id=d["project_id"],
        beneficiary=d["beneficiary"],
        total_tokens=float(d["total_tokens"]),
        cliff_days=int(d["cliff_days"]),
        linear_days=int(d["linear_days"]),
        start_ts=float(d.get("start_ts", time.time())),
    )
    return jsonify(_sched(s)), 201


@api.get("/vesting/<schedule_id>")
def get_vesting(schedule_id):
    ts = float(request.args.get("ts", time.time()))
    s = vesting._get(schedule_id)
    return jsonify({
        **_sched(s),
        "vested": vesting.vested_at(schedule_id, ts),
        "claimable": vesting.claimable(schedule_id, ts),
    })


@api.post("/vesting/<schedule_id>/claim")
def claim(schedule_id):
    ts = float(request.json.get("ts", time.time()))
    amount = vesting.claim(schedule_id, ts)
    return jsonify({"schedule_id": schedule_id, "claimed": amount})


@api.get("/vesting/beneficiary/<beneficiary>")
def vesting_for(beneficiary):
    return jsonify([_sched(s) for s in vesting.list_for(beneficiary)])


# --- agent ---

@api.post("/agent/analyze")
def agent_analyze():
    d = request.json
    result = analyze_project(d.get("description", ""))
    return jsonify(result)
