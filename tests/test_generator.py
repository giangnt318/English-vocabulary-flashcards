import json
import re

import pytest

from generator import (TEMPLATE_PATH, TYPE_OPTIONS, normalize_filename,
                       render_html, build_html)

TEMPLATE = TEMPLATE_PATH.read_text(encoding="utf-8")
ROWS = [
    {"word": " Postpone ", "type": "Động từ", "mean": "Hoãn", "ipa": "/poʊstˈpoʊn/"},
    {"word": "Paddle", "type": "Danh từ, Động từ", "mean": "Mái chèo; Chèo thuyền", "ipa": "/ˈpæd.əl/"},
]
VOCAB_RE = re.compile(r"const vocabData = \[(.*?)\];", re.S)


def vocab_items(html):
    body = VOCAB_RE.search(html).group(1)
    return json.loads("[" + body + "]")


def test_type_options():
    assert TYPE_OPTIONS == ["Danh từ", "Động từ", "Tính từ", "Trạng từ",
                            "Cụm động từ", "Cụm Danh từ", "Cụm Tính/ Trạng từ"]


def test_filename_appends_html():
    assert normalize_filename("Từ vựng Ms. Giang - 0112") == "Từ vựng Ms. Giang - 0112.html"


def test_filename_keeps_existing_ext():
    assert normalize_filename(" bai1.HTML ") == "bai1.HTML"


@pytest.mark.parametrize("bad", ["", "   ", ".html", "a/b", "a\\b", "a:b", "a*b",
                                 "a?b", 'a"b', "a<b", "a>b", "a|b"])
def test_filename_rejects_invalid(bad):
    with pytest.raises(ValueError):
        normalize_filename(bad)


def test_render_replaces_only_vocab():
    out = render_html(TEMPLATE, ROWS)
    assert "Appliance" not in out
    items = vocab_items(out)
    assert [i["id"] for i in items] == [1, 2]
    assert items[0] == {"id": 1, "word": "Postpone", "type": "Động từ",
                        "mean": "Hoãn", "ipa": "/poʊstˈpoʊn/"}
    t = VOCAB_RE.search(TEMPLATE)
    o = VOCAB_RE.search(out)
    assert out[:o.start()] == TEMPLATE[:t.start()]
    assert out[o.end():] == TEMPLATE[t.end():]


def test_render_escapes_js_breakers():
    rows = [{"word": "Say", "type": "Động từ", "mean": 'say "hi" \\ </script>', "ipa": "/seɪ/"}]
    out = render_html(TEMPLATE, rows)
    assert vocab_items(out)[0]["mean"] == 'say "hi" \\ </script>'
    assert out.count("</script>") == TEMPLATE.count("</script>")


def test_render_requires_single_vocab_block():
    with pytest.raises(ValueError):
        render_html("<html>no data</html>", ROWS)


def test_build_html_uses_template():
    out = build_html(ROWS)
    assert "Hoãn" in out and "function getBadgeClass" in out


def test_render_on_real_template_keeps_app_code():
    out = render_html(TEMPLATE, ROWS)
    assert "function getBadgeClass" in out
    assert out.startswith("﻿<!DOCTYPE html>")


def test_render_neutralises_html_comment_and_script_openers():
    rows = [{"word": "X", "type": "Danh từ", "mean": "a <!--<script> b", "ipa": "/x/"}]
    out = render_html(TEMPLATE, rows)
    block = VOCAB_RE.search(out).group(1)
    assert "<" not in block
    assert json.loads("[" + block + "]")[0]["mean"] == "a <!--<script> b"
