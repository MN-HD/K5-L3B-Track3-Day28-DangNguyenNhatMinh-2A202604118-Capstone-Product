"""So sánh theo cặp trên các ca chung của hai lần chạy."""
from __future__ import annotations

from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    counts = dict(both_pass=0, both_fail=0, fixed=0, broken=0)
    for cid in before.keys() & after.keys():
        if before[cid] == after[cid]:
            key = "both_pass" if before[cid] else "both_fail"
        else:
            key = "fixed" if after[cid] else "broken"
        counts[key] += 1
    return counts


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    n = fixed + broken
    tail = sum(comb(n, j) for j in range(min(fixed, broken) + 1))
    return min(1.0, 2 * tail / 2**n)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    return bool(frozen_sha.strip()) and sha_before.strip() == sha_after.strip() == frozen_sha.strip()


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    b, a = before["case_pass_hat_k"], after["case_pass_hat_k"]
    pairs = paired_table(b, a)
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": pairs,
        "mcnemar_p": round(mcnemar_exact_p(pairs["fixed"], pairs["broken"]), 6),
        "delta_pass_hat_k": round(after["pass_hat_k"] - before["pass_hat_k"], 4),
        "delta_cost_per_solved_vnd": round(after["cost_per_solved_vnd"] - before["cost_per_solved_vnd"], 4),
        "regressed_cases": sorted(cid for cid in b.keys() & a.keys() if b[cid] and not a[cid]),
    }
