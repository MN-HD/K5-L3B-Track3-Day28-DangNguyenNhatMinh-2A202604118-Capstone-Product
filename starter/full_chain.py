"""CP2 · Đo kết quả theo lượt chạy và theo ca."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    grouped = defaultdict(list)
    for trace in traces:
        grouped[trace["case_id"]].append(trace["checker"]["pass"])
    return dict(grouped)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    n = sum(map(len, by_case.values()))
    return sum(map(sum, by_case.values())) / n if n else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    if not by_case:
        return 0.0
    return sum(bool(runs) and all(runs) for runs in by_case.values()) / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    p = successes / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    radius = z * math.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / denom
    return max(0.0, center - radius), min(1.0, center + radius)


def cost_per_solved(total_cost: float, solved: int) -> float:
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    rank = max(1, math.ceil(q / 100 * len(values)))
    return float(sorted(values)[rank - 1])


def summarize_runs(traces: list[dict]) -> dict:
    grouped = runs_by_case(traces)
    reliable = {cid: all(grouped[cid]) for cid in sorted(grouped)}
    ci = wilson_interval(sum(reliable.values()), len(grouped))
    total = sum(t["cost_vnd"] for t in traces)
    solved = sum(map(sum, grouped.values()))
    latency = [t["latency_ms"] for t in traces]
    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        subset = runs_by_case([t for t in traces if t["kind"] == kind])
        by_kind[kind] = {"cases": len(subset), "pass_hat_k": round(pass_hat_k(subset), 4)}
    return {
        "n_cases": len(grouped),
        "k": max(map(len, grouped.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(grouped), 4),
        "pass_hat_k": round(pass_hat_k(grouped), 4),
        "pass_hat_k_ci95": [round(v, 4) for v in ci],
        "total_cost_vnd": round(total, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total, solved), 4),
        "latency_p50_ms": percentile(latency, 50),
        "latency_p95_ms": percentile(latency, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": reliable,
    }
