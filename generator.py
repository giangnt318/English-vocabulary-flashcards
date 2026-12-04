"""Tạo file flashcard HTML từ template bằng cách thay mảng `vocabData`."""
import json
import re
from pathlib import Path
from typing import Dict, List

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "templates" / "flashcard_template.html"

TYPE_OPTIONS = ["Danh từ", "Động từ", "Tính từ", "Trạng từ",
                "Cụm động từ", "Cụm Danh từ", "Cụm Tính/ Trạng từ"]

# Màu nhãn loại từ trong template (badge-noun/verb/adj/adv), theo loại từ đầu tiên — giống file mẫu 2511.
POS_TYPES = {"Danh từ": "noun", "Động từ": "verb", "Tính từ": "adj", "Trạng từ": "adv",
             "Cụm động từ": "verb", "Cụm Danh từ": "noun", "Cụm Tính/ Trạng từ": "adj"}

INVALID_CHARS = set('\\/:*?"<>|')
VOCAB_RE = re.compile(r"const vocabData = \[.*?\];", re.S)


def normalize_filename(name: str) -> str:
    name = name.strip()
    if not name.lower().endswith(".html"):
        name += ".html"
    if not name[:-5].strip():
        raise ValueError("Vui lòng nhập File name.")
    bad = sorted(INVALID_CHARS.intersection(name))
    if bad:
        raise ValueError("File name không được chứa ký tự: " + " ".join(bad))
    return name


def pos_type(types: str) -> str:
    first = types.split(",")[0].strip()
    return POS_TYPES.get(first, "noun")


def _item_js(item: Dict) -> str:
    # Đổi mọi "<" thành \u003c để chuỗi không thể đóng <script> hay mở <!-- trong HTML.
    return json.dumps(item, ensure_ascii=False).replace("<", "\\u003c")


def render_html(template: str, rows: List[Dict]) -> str:
    items = [
        {"id": i, "word": r["word"].strip(), "ipa": r["ipa"].strip(),
         "pos": r["type"].strip(), "posType": pos_type(r["type"]),
         "meaning": r["mean"].strip()}
        for i, r in enumerate(rows, start=1)
    ]
    block = "const vocabData = [\n" + ",\n".join("      " + _item_js(it) for it in items) + "\n    ];"
    if len(VOCAB_RE.findall(template)) != 1:
        raise ValueError("Template không có đúng một khối `const vocabData = [...]`.")
    return VOCAB_RE.sub(lambda _m: block, template)


def build_html(rows: List[Dict]) -> str:
    return render_html(TEMPLATE_PATH.read_text(encoding="utf-8"), rows)
