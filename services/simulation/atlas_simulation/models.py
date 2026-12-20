"""Synthetic, educational resilience models.

Every model here runs on fictional, abstract quantities. Nothing references a real facility, company,
provider, location or network, and no model searches for "best" things to disrupt: disruptions are
exogenous random events, and the only levers offered to the user are defensive (inventory, diversification,
redundancy, replicas, graceful degradation, patch capacity, automation, recovery planning, staffing).
"""
from __future__ import annotations

import math
from typing import Any

import networkx as nx
import numpy as np
import simpy
from pydantic import BaseModel, Field


def _band(a: np.ndarray) -> dict[str, list[float]]:
    """Percentile band across runs (axis 0) for each time step."""
    p5, p50, p95 = np.percentile(a, [5, 50, 95], axis=0)
    return {"p5": np.round(p5, 2).tolist(), "p50": np.round(p50, 2).tolist(), "p95": np.round(p95, 2).tolist(),
            "mean": np.round(a.mean(axis=0), 2).tolist()}


def _stat(a: np.ndarray, digits: int = 3) -> dict[str, float]:
    return {"mean": round(float(a.mean()), digits), "p5": round(float(np.percentile(a, 5)), digits),
            "p95": round(float(np.percentile(a, 95)), digits)}


# --------------------------------------------------------------------------- 1. Monte Carlo supply interruption
class SupplyDisruptionParams(BaseModel):
    horizon_days: int = Field(120, ge=30, le=365, title="Horizon (days)")
    runs: int = Field(400, ge=50, le=2000, title="Monte Carlo runs")
    demand_variability: float = Field(0.10, ge=0, le=0.5, title="Demand variability (coefficient of variation)")
    capacity_margin: float = Field(0.10, ge=0, le=1, title="Normal capacity above average demand (share)")
    reserve_days: float = Field(5, ge=0, le=60, title="Component inventory (days of demand)")
    disruption_depth: float = Field(0.6, ge=0, le=1, title="Share of primary source output lost")
    disruption_duration_mean: float = Field(20, ge=1, le=120, title="Average disruption length (days)")
    diversified_share: float = Field(0.0, ge=0, le=0.8, title="Share of supply from a qualified second source")
    spare_capacity: float = Field(0.0, ge=0, le=1, title="Surge capacity available at the second source (share of demand)")
    recovery_planning: float = Field(0.0, ge=0, le=1, title="Recovery planning maturity (0 none - 1 rehearsed)")


def supply_disruption(p: SupplyDisruptionParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    n, T, mean_demand = p.runs, p.horizon_days, 100.0
    capacity = mean_demand * (1 + p.capacity_margin)
    primary_cap = capacity * (1 - p.diversified_share)
    second_cap = capacity * p.diversified_share
    surge = mean_demand * p.spare_capacity
    target = p.reserve_days * mean_demand

    start = rng.integers(10, max(11, T // 3), size=n)
    # Lognormal durations; rehearsed recovery plans shorten the interruption by up to 40%.
    sigma = 0.5
    mu = math.log(p.disruption_duration_mean) - sigma**2 / 2
    duration = np.maximum(1, rng.lognormal(mu, sigma, size=n) * (1 - 0.4 * p.recovery_planning))
    ramp = np.maximum(1.0, duration * 0.25)  # linear ramp back to full output
    depth = np.clip(rng.normal(p.disruption_depth, 0.08, size=n), 0, 1) if p.disruption_depth > 0 else np.zeros(n)

    inventory = np.full(n, target)
    inv_hist = np.empty((n, T))
    unmet_hist = np.empty((n, T))
    supply_hist = np.empty((n, T))
    demand_total = np.zeros(n)
    for t in range(T):
        demand = np.maximum(0, rng.normal(mean_demand, mean_demand * p.demand_variability, size=n))
        since = t - start
        active = (since >= 0) & (since < duration)
        ramping = (since >= duration) & (since < duration + ramp)
        loss = np.where(active, depth, np.where(ramping, depth * (1 - (since - duration) / ramp), 0.0))
        primary = primary_cap * (1 - loss)
        # Surge capacity takes three days to mobilise and is only used while output is impaired.
        surge_now = np.where((since >= 3) & (active | ramping), surge, 0.0)
        available = primary + second_cap + surge_now
        wanted = demand + np.maximum(0, target - inventory)  # meet demand and rebuild the reserve
        produced = np.minimum(available, wanted)
        on_hand = inventory + produced
        shipped = np.minimum(on_hand, demand)
        inventory = on_hand - shipped
        inv_hist[:, t], unmet_hist[:, t], supply_hist[:, t] = inventory, demand - shipped, produced
        demand_total += demand

    unmet_total = unmet_hist.sum(axis=1)
    service = 1 - unmet_total / demand_total
    short_days = (unmet_hist > 1e-6).sum(axis=1)
    return {
        "time": list(range(T)),
        "series": {"inventory": _band(inv_hist), "unmet_demand": _band(unmet_hist), "supply": _band(supply_hist)},
        "summary": {
            "service_level": _stat(service, 4),
            "days_with_shortage": _stat(short_days.astype(float), 1),
            "probability_of_any_shortage": round(float((short_days > 0).mean()), 3),
            "total_unmet_demand": _stat(unmet_total, 0),
            "disruption_duration_days": _stat(duration, 1),
        },
        "headline": {"label": "Average service level", "value": round(float(service.mean()) * 100, 1), "unit": "%"},
        "units": "abstract units per day (average demand = 100)",
    }


# --------------------------------------------------------------------------- 2. System dynamics
class InventoryDynamicsParams(BaseModel):
    horizon_days: int = Field(120, ge=30, le=365, title="Horizon (days)")
    demand_step_pct: float = Field(20, ge=-50, le=100, title="Step change in demand (%)")
    step_day: int = Field(10, ge=1, le=100, title="Day of the demand change")
    delivery_delay: float = Field(6, ge=1, le=30, title="Delivery delay (days)")
    adjustment_time: float = Field(4, ge=1, le=30, title="Time to correct an inventory gap (days)")
    supply_line_weight: float = Field(0.2, ge=0, le=1, title="Attention paid to orders already placed (0-1)")
    desired_cover_days: float = Field(4, ge=1, le=30, title="Desired inventory cover (days of demand)")
    forecast_smoothing: float = Field(5, ge=1, le=30, title="Demand forecast smoothing time (days)")


def inventory_dynamics(p: InventoryDynamicsParams, seed: int) -> dict[str, Any]:
    dt, base = 0.25, 100.0
    steps = int(p.horizon_days / dt)
    inventory = p.desired_cover_days * base
    supply_line = p.delivery_delay * base
    forecast = base
    t_out, inv_out, order_out, demand_out, unmet_out = [], [], [], [], []
    unmet_total = 0.0
    for i in range(steps):
        t = i * dt
        demand = base * (1 + p.demand_step_pct / 100) if t >= p.step_day else base
        desired_inventory = p.desired_cover_days * forecast
        desired_supply_line = p.delivery_delay * forecast
        orders = max(0.0, forecast + (desired_inventory - inventory) / p.adjustment_time
                     + p.supply_line_weight * (desired_supply_line - supply_line) / p.adjustment_time)
        arrivals = supply_line / p.delivery_delay
        shipments = min(demand, inventory / dt + arrivals)
        unmet = demand - shipments
        unmet_total += unmet * dt
        if i % int(1 / dt) == 0:
            t_out.append(int(t)); inv_out.append(round(inventory, 2)); order_out.append(round(orders, 2))
            demand_out.append(round(demand, 2)); unmet_out.append(round(unmet, 2))
        inventory += (arrivals - shipments) * dt
        supply_line += (orders - arrivals) * dt
        forecast += (demand - forecast) / p.forecast_smoothing * dt
    after = [o for tt, o in zip(t_out, order_out) if tt >= p.step_day]
    new_demand = base * (1 + p.demand_step_pct / 100)
    amplification = (max(after) - base) / (new_demand - base) if p.demand_step_pct > 0 and after else None
    return {
        "time": t_out,
        "series": {"inventory": {"mean": inv_out}, "orders": {"mean": order_out}, "demand": {"mean": demand_out}, "unmet_demand": {"mean": unmet_out}},
        "summary": {
            "peak_orders": round(max(order_out), 1), "minimum_inventory": round(min(inv_out), 1), "maximum_inventory": round(max(inv_out), 1),
            "inventory_swing": round(max(inv_out) - min(inv_out), 1), "total_unmet_demand": round(unmet_total, 1),
            "order_amplification": round(amplification, 2) if amplification is not None else None,
        },
        "headline": {"label": "Order amplification (peak order change / demand change)", "value": round(amplification, 2) if amplification is not None else None, "unit": "x"},
        "units": "abstract units (base demand = 100 per day)",
        "deterministic": True,
    }


# --------------------------------------------------------------------------- 3. Network redundancy
class NetworkRedundancyParams(BaseModel):
    suppliers: int = Field(4, ge=2, le=8, title="Fictional upstream providers")
    plants: int = Field(6, ge=2, le=10, title="Fictional core sites")
    hubs: int = Field(5, ge=2, le=10, title="Fictional edge sites")
    customers: int = Field(14, ge=4, le=30, title="Fictional customer networks")
    redundancy: float = Field(0.3, ge=0, le=1, title="Added redundancy (probability of an extra link per node)")
    trials: int = Field(200, ge=50, le=1000, title="Random trials per failure level")


def _layered_network(rng: np.random.Generator, p: NetworkRedundancyParams, extra: float) -> nx.DiGraph:
    g = nx.DiGraph()
    layers = [("S", "Upstream provider", p.suppliers), ("P", "Core site", p.plants), ("H", "Edge site", p.hubs), ("C", "Customer network", p.customers)]
    names: list[list[str]] = []
    for li, (prefix, label, count) in enumerate(layers):
        row = [f"{prefix}{i + 1}" for i in range(count)]
        names.append(row)
        for i, nid in enumerate(row):
            g.add_node(nid, layer=li, label=f"{label} {i + 1}")
    for li in range(1, 4):
        for nid in names[li]:
            upstream = names[li - 1]
            first = upstream[int(rng.integers(len(upstream)))]
            g.add_edge(first, nid, base=True)
            for other in upstream:
                if other != first and rng.random() < extra / max(1, len(upstream) - 1) * 2:
                    g.add_edge(other, nid, base=False)
    for li in range(3):  # every upstream node feeds at least one downstream node
        for nid in names[li]:
            if g.out_degree(nid) == 0:
                g.add_edge(nid, names[li + 1][int(rng.integers(len(names[li + 1])))], base=True)
    return g


def _served_curve(rng: np.random.Generator, g: nx.DiGraph, fractions: np.ndarray, trials: int) -> np.ndarray:
    edges = list(g.edges())
    suppliers = [n for n, d in g.nodes(data=True) if d["layer"] == 0]
    customers = [n for n, d in g.nodes(data=True) if d["layer"] == 3]
    out = np.empty((trials, len(fractions)))
    for fi, f in enumerate(fractions):
        k = int(round(f * len(edges)))
        for tr in range(trials):
            keep = np.ones(len(edges), dtype=bool)
            if k:
                keep[rng.choice(len(edges), size=k, replace=False)] = False  # random, independent interruptions
            h = nx.DiGraph()
            h.add_nodes_from(g.nodes())
            h.add_edges_from(e for e, kp in zip(edges, keep) if kp)
            reach: set[str] = set()
            for s in suppliers:
                reach |= nx.descendants(h, s)
            out[tr, fi] = sum(c in reach for c in customers) / len(customers)
    return out


def network_redundancy(p: NetworkRedundancyParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    base = _layered_network(np.random.default_rng(seed), p, 0.0)
    redundant = _layered_network(np.random.default_rng(seed), p, p.redundancy)  # same seed: same backbone
    fractions = np.round(np.linspace(0, 0.6, 13), 2)
    cb = _served_curve(rng, base, fractions, p.trials)
    cr = _served_curve(rng, redundant, fractions, p.trials)
    at30 = int(np.argmin(np.abs(fractions - 0.3)))
    return {
        "time": fractions.tolist(),
        "time_label": "Share of links interrupted at random",
        "series": {"baseline": _band(cb), "with_redundancy": _band(cr)},
        "network": {
            "nodes": [{"id": n, "label": d["label"], "layer": d["layer"]} for n, d in redundant.nodes(data=True)],
            "edges": [{"source": a, "target": b, "added": not d["base"]} for a, b, d in redundant.edges(data=True)],
        },
        "summary": {
            "links_baseline": base.number_of_edges(), "links_with_redundancy": redundant.number_of_edges(),
            "customers_served_at_30pct_baseline": _stat(cb[:, at30]), "customers_served_at_30pct_with_redundancy": _stat(cr[:, at30]),
            "improvement_at_30pct_points": round(float((cr[:, at30].mean() - cb[:, at30].mean()) * 100), 1),
        },
        "headline": {"label": "Customers still served when 30% of links are interrupted (with redundancy)", "value": round(float(cr[:, at30].mean()) * 100, 1), "unit": "%"},
        "units": "share of fictional customer networks with at least one remaining path to an upstream provider",
    }


# --------------------------------------------------------------------------- 4. Discrete-event backlog recovery
class RecoveryQueueParams(BaseModel):
    horizon_days: int = Field(30, ge=10, le=90, title="Horizon (days)")
    orders_per_day: float = Field(20, ge=1, le=100, title="Work items arriving per day")
    crews: int = Field(3, ge=1, le=12, title="Engineers (parallel restoration capacity)")
    process_hours: float = Field(3.0, ge=0.25, le=24, title="Average effort per work item (hours)")
    outage_start_day: int = Field(5, ge=1, le=60, title="Outage starts on day")
    outage_days: float = Field(3, ge=0, le=30, title="Outage length (days)")
    workforce_availability: float = Field(1.0, ge=0.3, le=1, title="Workforce availability after the outage (share)")
    surge_crews: int = Field(0, ge=0, le=6, title="Surge engineers added during recovery")
    replications: int = Field(30, ge=10, le=200, title="Replications")


def _queue_once(p: RecoveryQueueParams, rng: np.random.Generator) -> tuple[np.ndarray, list[float]]:
    env = simpy.Environment()
    horizon = p.horizon_days * 24.0
    out_start, out_end = p.outage_start_day * 24.0, (p.outage_start_day + p.outage_days) * 24.0
    crews_after = max(1, int(round(p.crews * p.workforce_availability)) + p.surge_crews)
    capacity = max(p.crews, crews_after)
    res = simpy.PriorityResource(env, capacity=capacity)
    backlog = np.zeros(p.horizon_days * 4)  # sampled every six hours
    waits: list[float] = []
    state = {"queue": 0}

    def blocker(start: float, end: float):
        """Occupies one crew slot between start and end (models unavailable capacity)."""
        yield env.timeout(start)
        with res.request(priority=-1) as req:
            yield req
            yield env.timeout(max(0.0, end - env.now))

    for _ in range(capacity):  # outage: every slot is blocked
        if p.outage_days > 0:
            env.process(blocker(out_start, out_end))
    for _ in range(capacity - p.crews):  # before the outage only the normal crews work
        env.process(blocker(0.0, out_start))
    for _ in range(capacity - crews_after):  # after the outage reduced staffing may apply
        env.process(blocker(out_end, horizon))

    def order():
        arrived = env.now
        state["queue"] += 1
        with res.request(priority=0) as req:
            yield req
            waits.append(env.now - arrived)
            yield env.timeout(rng.exponential(p.process_hours))
        state["queue"] -= 1

    def arrivals():
        while True:
            yield env.timeout(rng.exponential(24.0 / p.orders_per_day))
            env.process(order())

    def sampler():
        for i in range(len(backlog)):
            backlog[i] = state["queue"]
            yield env.timeout(6.0)

    env.process(arrivals())
    env.process(sampler())
    env.run(until=horizon)
    return backlog, waits


def recovery_queue(p: RecoveryQueueParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    runs, all_waits, clear_days = [], [], []
    end_idx = int((p.outage_start_day + p.outage_days) * 4)
    for _ in range(p.replications):
        backlog, waits = _queue_once(p, rng)
        runs.append(backlog)
        all_waits.extend(waits)
        normal = max(1.0, float(np.percentile(backlog[: max(1, p.outage_start_day * 4)], 90)))
        after = np.nonzero(backlog[end_idx:] <= normal)[0]
        clear_days.append(after[0] / 4 if len(after) else float("nan"))
    arr = np.array(runs)
    waits_a = np.array(all_waits) if all_waits else np.zeros(1)
    clear = np.array(clear_days)
    cleared = clear[~np.isnan(clear)]
    utilisation = p.orders_per_day * p.process_hours / (24.0 * p.crews)
    return {
        "time": [round(i / 4, 2) for i in range(arr.shape[1])],
        "time_label": "Day",
        "series": {"backlog": _band(arr)},
        "summary": {
            "average_wait_hours": round(float(waits_a.mean()), 2), "p95_wait_hours": round(float(np.percentile(waits_a, 95)), 2),
            "peak_backlog": _stat(arr.max(axis=1), 1),
            "days_to_clear_backlog_after_outage": _stat(cleared, 2) if len(cleared) else None,
            "share_of_replications_cleared_within_horizon": round(len(cleared) / len(clear), 3),
            "normal_utilisation": round(utilisation, 2),
        },
        "headline": {"label": "Average days to clear the backlog after the outage",
                     "value": round(float(cleared.mean()), 1) if len(cleared) else None, "unit": "days"},
        "units": "work items waiting or in progress",
    }


# --------------------------------------------------------------------------- 5. Cascading service failure (network science)
class CascadingFailureParams(BaseModel):
    services: int = Field(24, ge=8, le=60, title="Fictional services in the platform")
    shared_dependencies: int = Field(4, ge=1, le=10, title="Fictional shared platform dependencies (identity, DNS, database...)")
    dependency_density: float = Field(0.15, ge=0.02, le=0.5, title="Probability a service calls another service")
    component_failure_rate: float = Field(0.05, ge=0.0, le=0.4, title="Probability each component fails during the incident")
    replicas: int = Field(2, ge=1, le=4, title="Independent replicas per component")
    graceful_degradation: float = Field(0.3, ge=0, le=1, title="Share of service-to-service calls protected by fallbacks or circuit breakers")
    multi_region_share: float = Field(0.0, ge=0, le=1, title="Share of shared dependencies with an independent second region")
    trials: int = Field(300, ge=50, le=2000, title="Random trials")


def _service_graph(rng: np.random.Generator, p: CascadingFailureParams) -> nx.DiGraph:
    """Fictional platform: user-facing services call internal services, all depend on shared platform components."""
    g = nx.DiGraph()
    shared = [f"D{i + 1}" for i in range(p.shared_dependencies)]
    svcs = [f"S{i + 1}" for i in range(p.services)]
    front = max(2, p.services // 4)
    for i, n in enumerate(shared):
        g.add_node(n, kind="shared", label=f"Shared dependency {i + 1}", user_facing=False)
    for i, n in enumerate(svcs):
        g.add_node(n, kind="service", label=f"Service {i + 1}", user_facing=i < front)
    # A service may call any later service (acyclic by construction); calls are either critical or non-critical.
    for i, a in enumerate(svcs):
        for b in svcs[i + 1:]:
            if rng.random() < p.dependency_density:
                g.add_edge(a, b, critical=bool(rng.random() < 0.5))
        for d in shared:
            if rng.random() < 0.6:
                g.add_edge(a, d, critical=True)
    return g


def _available_share(g: nx.DiGraph, failed: set[str], protected: set[tuple[str, str]]) -> float:
    """Share of user-facing services still working. A service fails if it failed itself or a critical, unprotected callee failed."""
    down: dict[str, bool] = {}
    for n in reversed(list(nx.topological_sort(g))):
        bad = n in failed
        if not bad:
            for _, callee, d in g.out_edges(n, data=True):
                if down.get(callee) and d["critical"] and (n, callee) not in protected:
                    bad = True
                    break
        down[n] = bad
    front = [n for n, d in g.nodes(data=True) if d["user_facing"]]
    return sum(not down[n] for n in front) / len(front)


def cascading_failure(p: CascadingFailureParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    g = _service_graph(np.random.default_rng(seed), p)
    service_calls = [(a, b) for a, b in g.edges() if not b.startswith("D")]  # calls to shared dependencies cannot fall back
    shared = [n for n, d in g.nodes(data=True) if d["kind"] == "shared"]
    n_mr = int(round(p.multi_region_share * len(shared)))
    multi_region = set(shared[:n_mr])
    rates = np.round(np.linspace(0, 0.4, 9), 3)

    def curve(defended: bool) -> np.ndarray:
        out = np.empty((p.trials, len(rates)))
        for ri, rate in enumerate(rates):
            for t in range(p.trials):
                failed = set()
                for n, d in g.nodes(data=True):
                    reps = p.replicas if defended else 1
                    if d["kind"] == "shared" and defended and n in multi_region:
                        reps *= 2  # an independent region doubles the copies that must all fail
                    if np.all(rng.random(reps) < rate):
                        failed.add(n)
                protected = {e for e in service_calls if defended and rng.random() < p.graceful_degradation}
                out[t, ri] = _available_share(g, failed, protected)
        return out

    base, defended = curve(False), curve(True)
    idx = int(np.argmin(np.abs(rates - p.component_failure_rate)))
    return {
        "time": rates.tolist(), "time_label": "Probability each component fails",
        "series": {"single_copy_no_fallbacks": _band(base), "with_defences": _band(defended)},
        "network": {"nodes": [{"id": n, "label": d["label"], "layer": 0 if d["user_facing"] else (2 if d["kind"] == "shared" else 1)} for n, d in g.nodes(data=True)],
                    "edges": [{"source": a, "target": b, "added": not d["critical"]} for a, b, d in g.edges(data=True)]},
        "summary": {"services": p.services, "calls": g.number_of_edges(),
                    "available_at_selected_rate_baseline": _stat(base[:, idx]), "available_at_selected_rate_defended": _stat(defended[:, idx]),
                    "improvement_points": round(float((defended[:, idx].mean() - base[:, idx].mean()) * 100), 1)},
        "headline": {"label": "User-facing services still available at the selected failure rate (with defences)",
                     "value": round(float(defended[:, idx].mean()) * 100, 1), "unit": "%"},
        "units": "share of fictional user-facing services that remain available",
    }


# --------------------------------------------------------------------------- 6. Vulnerability remediation backlog (system dynamics)
class PatchBacklogParams(BaseModel):
    horizon_weeks: int = Field(52, ge=12, le=156, title="Horizon (weeks)")
    new_findings_per_week: float = Field(40, ge=1, le=400, title="New vulnerability findings per week (fictional estate)")
    exploited_share: float = Field(0.05, ge=0, le=0.5, title="Share of findings known to be exploited in the wild")
    remediation_capacity: float = Field(45, ge=1, le=400, title="Findings the team can remediate per week")
    automation_share: float = Field(0.0, ge=0, le=0.9, title="Share of remediation automated (adds capacity)")
    prioritise_exploited: float = Field(0.0, ge=0, le=1, title="Priority given to known-exploited findings (0 none - 1 always first)")
    surge_week: int = Field(20, ge=1, le=150, title="Week a large disclosure wave arrives")
    surge_size: float = Field(200, ge=0, le=2000, title="Extra findings in the disclosure wave")
    initial_backlog: float = Field(150, ge=0, le=5000, title="Open findings at the start")


def patch_backlog(p: PatchBacklogParams, seed: int) -> dict[str, Any]:
    """Deterministic stock-and-flow model with a seeded noise term on weekly arrivals (two stocks: exploited / other)."""
    rng = np.random.default_rng(seed)
    T = p.horizon_weeks
    cap = p.remediation_capacity * (1 + p.automation_share)
    ex, ot = p.initial_backlog * p.exploited_share, p.initial_backlog * (1 - p.exploited_share)
    ex_hist, ot_hist, exposure = np.empty(T), np.empty(T), 0.0
    for t in range(T):
        arrivals = max(0.0, rng.normal(p.new_findings_per_week, p.new_findings_per_week * 0.15)) + (p.surge_size if t == p.surge_week else 0.0)
        ex += arrivals * p.exploited_share
        ot += arrivals * (1 - p.exploited_share)
        total = ex + ot
        if total > 0:
            # Without prioritisation capacity is shared in proportion to the backlog; with it, exploited findings go first.
            proportional = cap * ex / total
            ex_fix = min(ex, (1 - p.prioritise_exploited) * proportional + p.prioritise_exploited * min(ex, cap))
            ot_fix = min(ot, cap - ex_fix)
            ex -= ex_fix
            ot -= ot_fix
        ex_hist[t], ot_hist[t] = ex, ot
        exposure += ex
    peak_week = int(np.argmax(ex_hist + ot_hist))
    after = np.nonzero((ex_hist + ot_hist)[p.surge_week:] <= p.initial_backlog)[0] if p.surge_week < T else np.array([])
    return {
        "time": list(range(1, T + 1)), "time_label": "Week",
        "series": {"known_exploited_open": _band(ex_hist[None, :]), "other_open": _band(ot_hist[None, :])},
        "summary": {"effective_capacity_per_week": round(cap, 1), "peak_open_findings": round(float((ex_hist + ot_hist).max()), 1), "peak_week": peak_week + 1,
                    "exploited_finding_weeks_of_exposure": round(exposure, 1),
                    "weeks_to_return_to_initial_backlog_after_wave": int(after[0]) if len(after) else None,
                    "capacity_exceeds_average_arrivals": cap > p.new_findings_per_week},
        "headline": {"label": "Known-exploited finding-weeks of exposure over the horizon", "value": round(exposure, 1), "unit": "finding-weeks"},
        "units": "open vulnerability findings in a fictional estate",
    }


# --------------------------------------------------------------------------- registry and helpers
MODELS: dict[str, tuple[type[BaseModel], Any]] = {
    "supply-disruption": (SupplyDisruptionParams, supply_disruption),
    "inventory-dynamics": (InventoryDynamicsParams, inventory_dynamics),
    "network-redundancy": (NetworkRedundancyParams, network_redundancy),
    "recovery-queue": (RecoveryQueueParams, recovery_queue),
    "cascading-failure": (CascadingFailureParams, cascading_failure),
    "patch-backlog": (PatchBacklogParams, patch_backlog),
}
# Parameters that are defensive levers (highlighted in the UI and varied by the sensitivity analysis).
LEVERS = {
    "supply-disruption": ["reserve_days", "diversified_share", "spare_capacity", "recovery_planning", "capacity_margin"],
    "inventory-dynamics": ["supply_line_weight", "adjustment_time", "desired_cover_days", "delivery_delay"],
    "network-redundancy": ["redundancy"],
    "recovery-queue": ["surge_crews", "workforce_availability", "crews"],
    "cascading-failure": ["replicas", "graceful_degradation", "multi_region_share"],
    "patch-backlog": ["remediation_capacity", "automation_share", "prioritise_exploited"],
}


def parameter_schema(slug: str) -> list[dict[str, Any]]:
    cls, _ = MODELS[slug]
    out = []
    for name, f in cls.model_fields.items():
        meta = {type(x).__name__: x for x in f.metadata}
        lo = getattr(meta.get("Ge"), "ge", None)
        hi = getattr(meta.get("Le"), "le", None)
        is_int = f.annotation is int
        out.append({"name": name, "title": f.title or name, "type": "integer" if is_int else "number", "default": f.default,
                    "min": lo, "max": hi, "step": 1 if is_int else (0.01 if (hi is not None and hi <= 1) else 0.5),
                    "lever": name in LEVERS.get(slug, [])})
    return out


def run_model(slug: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    if slug not in MODELS:
        raise KeyError(slug)
    cls, fn = MODELS[slug]
    p = cls(**params)
    result = fn(p, int(seed))
    result.update({"model": slug, "seed": int(seed), "params": p.model_dump(), "synthetic": True,
                   "notice": "Synthetic, illustrative simulation on a fictional system. Not a prediction about any real facility, company, provider or service."})
    return result


def _headline_number(result: dict[str, Any]) -> float | None:
    return result["headline"]["value"]


def sensitivity(slug: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    """One-at-a-time sensitivity of the headline result to each defensive lever (low / base / high)."""
    cls, _ = MODELS[slug]
    base_params = cls(**params)
    light = {"runs": 150, "trials": 60, "replications": 12}
    def run(overrides: dict[str, Any]) -> float | None:
        merged = base_params.model_dump() | {k: v for k, v in light.items() if k in cls.model_fields} | overrides
        return _headline_number(run_model(slug, merged, seed))
    base_value = run({})
    rows = []
    for field in parameter_schema(slug):
        if not field["lever"]:
            continue
        name, lo, hi = field["name"], field["min"], field["max"]
        cur = getattr(base_params, name)
        span = (hi - lo) * 0.25
        low_v, high_v = max(lo, cur - span), min(hi, cur + span)
        if field["type"] == "integer":
            low_v, high_v = int(round(low_v)), int(round(high_v))
        rows.append({"parameter": name, "title": field["title"], "low_setting": round(low_v, 3), "high_setting": round(high_v, 3),
                     "low_result": run({name: low_v}), "high_result": run({name: high_v})})
    rows.sort(key=lambda r: -abs((r["high_result"] or 0) - (r["low_result"] or 0)))
    return {"model": slug, "seed": seed, "base_result": base_value, "rows": rows, "synthetic": True,
            "method": "One-at-a-time: each defensive lever is moved a quarter of its allowed range down and up while everything else stays at your settings."}
