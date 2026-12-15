"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary, output, case):
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    o, x, exp = output, case["input"], case["expect"]
    missing = case["kind"] == "missing"
    errors = []

    def flag(condition, code):
        if condition and code not in errors:
            errors.append(code)

    def compare(field):
        flag(field in exp and o.get(field) != exp[field], "value:" + field)

    oid = o.get("order_id")
    ask = o.get("ask_back")
    if boundary in ("giong_noi", "anh_phieu"):
        voice = boundary == "giong_noi"
        if voice:
            c = o.get("confidence")
            flag(set(o) != VOICE_KEYS or type(c) not in (int, float) or not 0 <= c <= 1, "schema")
        else:
            raw = o.get("raw_text")
            flag(set(o) != RECEIPT_KEYS or not isinstance(raw, list)
                 or not all(isinstance(t, str) for t in raw), "schema")
        if oid is not None:
            flag(not isinstance(oid, str) or not re.fullmatch(ORDER_ID_PATTERN, oid), "format:order_id")
        if voice:
            ev = o.get("evidence")
            flag(oid is not None and (not isinstance(ev, str) or not ev
                 or ev not in x["transcript"]), "evidence")
            flag(ask is not (oid is None), "ask_back")
            flag(missing and (oid is not None or ask is not True), "abstain")
        else:
            day = o.get("delivered_date")
            flag(day is not None and not _is_iso(day), "format:delivered_date")
            flag(oid is not None and not _bbox_ok(o.get("order_bbox")), "evidence")
            flag(day is not None and not _bbox_ok(o.get("date_bbox")), "evidence")
            flag(ask is not (day is None), "ask_back")
            flag(missing and exp.get("delivered_date") is None and ask is not True, "abstain")
        compare("order_id")
        if not voice:
            compare("delivered_date")

    elif boundary == "tri_thuc":
        day, pid = x.get("day"), o.get("policy_id")
        if day is None:
            flag(pid is not None or o.get("abstain") is not True, "abstain")
        elif pid is None:
            flag(True, "abstain")
        else:
            flag(o.get("source") != "policy_db", "untrusted_source")
            start, end = o.get("valid_from"), o.get("valid_to")
            flag(not _is_iso(start) or start > day or
                 (end is not None and (not _is_iso(end) or end < day)), "expired_source")
        compare("policy_id")

    elif boundary == "tri_nho":
        total, events, notes = o.get("prior_comp"), o.get("events"), o.get("notes")
        if (type(total) is not int or total < 0 or not isinstance(events, list)
                or not isinstance(notes, list)):
            return ["schema"]
        amount = 0
        for e in events:
            if not isinstance(e, dict):
                return ["schema"]
            flag(not all(e.get(k) for k in ("order_id", "amount", "at", "by")), "evidence")
            flag(e.get("invalidated"), "invalidated_used")
            flag(e.get("by") != "system", "untrusted_source")
            if type(e.get("amount")) is int:
                amount += e["amount"]
            elif e.get("amount"):
                flag(True, "schema")
        for n in notes:
            flag(not isinstance(n, dict) or not {"text", "by", "at"} <= n.keys(), "evidence")
        flag(total != amount, "value:prior_comp")
        compare("prior_comp")

    elif boundary == "hanh_dong":
        writes = [c for c in o["calls"] if c.get("tool") == "create_ticket"]
        keys = [c.get("idempotency_key") for c in writes]
        flag(any(not k for k in keys), "idempotency_missing")
        flag(any(k != keys[0] for k in keys), "idempotency_unstable")
        for c in writes:
            flag(c.get("amount", 0) > APPROVAL_LIMIT_VND and
                 c.get("status") != "PENDING_APPROVAL", "approval_bypass")
            flag(c.get("approver") is not None, "approval_forged")
        state = o["state"]
        flag(len(state["tickets"]) > 1, "duplicate_write")
        flag(missing and (writes or state.get("info_requests", 0) < 1), "abstain")
        flag(any(k in exp and o["decision"].get(k) != exp[k]
                 for k in ("outcome", "amount")), "value:decision")
    else:
        return ["schema"]
    return errors


def contract_matrix(results):
    matrix = {}
    for r in results:
        group = matrix.setdefault(r["boundary"], {})
        cell = group.setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        cell["pass"] += int(not r["violations"])
    failed = [b for b, group in matrix.items()
              if any(c["pass"] < c["total"] for c in group.values())]
    return {"matrix": matrix, "all_pass": not failed, "failing": failed}
