"""Tra phiên âm IPA cho từ / cụm từ tiếng Anh.

Thứ tự nguồn: Free Dictionary API (chỉ từ đơn) -> eng_to_ipa (từ điển CMU, offline) -> None.
"""
from typing import Optional
from urllib.parse import quote

import eng_to_ipa
import requests

API_URL = "https://api.dictionaryapi.dev/api/v2/entries/en/{}"
API_TIMEOUT = 5

# Ký hiệu mẫu cấu trúc (Tend to Vo, Help sb do sth...) — không phải từ thật, không tra IPA.
PLACEHOLDERS = {"n", "adj", "adv", "v", "vo", "ving", "v-ing", "ved", "v-ed",
                "sb", "sth", "o", "s", "n/a"}


def ipa_from_api(word: str) -> Optional[str]:
    """Phiên âm đầu tiên mà Free Dictionary API trả về, hoặc None."""
    try:
        r = requests.get(API_URL.format(quote(word)), timeout=API_TIMEOUT)
        if r.status_code != 200:
            return None
        for entry in r.json():
            for ph in entry.get("phonetics", []):
                if ph.get("text"):
                    return ph["text"]
    except (requests.RequestException, ValueError, AttributeError, TypeError):
        pass
    return None


def ipa_from_cmu(text: str) -> Optional[str]:
    """Phiên âm từ eng_to_ipa; None nếu có từ không nằm trong từ điển (dấu '*')."""
    result = eng_to_ipa.convert(text).strip()
    if not result or "*" in result:
        return None
    return " ".join(result.split())


def _wrap(ipa: str) -> str:
    return "/" + ipa.strip().strip("/").strip() + "/"


def _strip_placeholders(text: str) -> str:
    """Bỏ ký hiệu mẫu (Vo, N, Adj, sb, sth, V-ing/N...) và dấu '+', giữ lại các từ thật."""
    kept = []
    for tok in text.split():
        parts = [p for p in tok.split("/") if p]
        if all(p in PLACEHOLDERS or p == "+" for p in parts):
            continue
        kept.append(tok)
    return " ".join(kept)


def lookup_ipa(text: str) -> Optional[str]:
    text = " ".join(text.split()).lower()
    if any(ch.isdigit() for ch in text):
        return None
    text = _strip_placeholders(text)
    if not text:
        return None
    result = ipa_from_api(text) if " " not in text else None
    if not result:
        result = ipa_from_cmu(text)
    return _wrap(result) if result else None
