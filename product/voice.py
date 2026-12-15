"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_PREFIX = re.compile(r"\bdh[\s-]?(\d{3})\b|\bđê\s+hát\b", re.I)
_TOKEN = re.compile(r"\w+")


def parse(transcript: str) -> dict:
    """Ưu tiên mã sau cùng và giữ nguyên đoạn bằng chứng."""
    missing = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    matches = list(_PREFIX.finditer(transcript))
    if not matches:
        return missing
    match = matches[-1]
    digits = match.group(1)
    end = match.end()
    confidence = 0.95
    if digits is None:
        digits = ""
        confidence = 0.8
        for token in _TOKEN.finditer(transcript, end):
            word = token.group().lower()
            if word in FILLERS:
                continue
            if word not in WORD2DIGIT:
                break
            digits += WORD2DIGIT[word]
            end = token.end()
            if len(digits) == 3:
                break
        if len(digits) != 3:
            return missing
    return {"order_id": "DH-" + digits, "confidence": confidence,
            "evidence": transcript[match.start():end], "ask_back": False}
