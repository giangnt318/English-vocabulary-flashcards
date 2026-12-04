import pytest
import requests

import ipa_lookup
from ipa_lookup import lookup_ipa


class FakeResp:
    def __init__(self, status, data=None):
        self.status_code = status
        self._data = data

    def json(self):
        return self._data


def api_returns(monkeypatch, text, calls=None):
    def fake_get(url, timeout=None):
        if calls is not None:
            calls.append(url)
        return FakeResp(200, [{"phonetics": [{"text": ""}, {"text": text}]}])
    monkeypatch.setattr(ipa_lookup.requests, "get", fake_get)


def api_fails(monkeypatch, calls=None):
    def fake_get(url, timeout=None):
        if calls is not None:
            calls.append(url)
        raise requests.ConnectionError("offline")
    monkeypatch.setattr(ipa_lookup.requests, "get", fake_get)


def test_api_result_used_first(monkeypatch):
    api_returns(monkeypatch, "/ˈskɛ.dʒu.əl/")
    assert lookup_ipa("schedule") == "/ˈskɛ.dʒu.əl/"


def test_api_failure_falls_back_to_cmu(monkeypatch):
    api_fails(monkeypatch)
    assert lookup_ipa("schedule") == "/ˈskɛʤʊl/"


def test_api_404_falls_back_to_cmu(monkeypatch):
    monkeypatch.setattr(ipa_lookup.requests, "get", lambda url, timeout=None: FakeResp(404))
    assert lookup_ipa("schedule") == "/ˈskɛʤʊl/"


def test_api_bad_json_falls_back_to_cmu(monkeypatch):
    class Bad(FakeResp):
        def json(self):
            raise ValueError("bad json")
    monkeypatch.setattr(ipa_lookup.requests, "get", lambda url, timeout=None: Bad(200))
    assert lookup_ipa("schedule") == "/ˈskɛʤʊl/"


def test_phrase_skips_api_and_uses_cmu(monkeypatch):
    calls = []
    api_fails(monkeypatch, calls)
    assert lookup_ipa("take it for granted") == "/teɪk ɪt fər ˈgrænɪd/"
    assert calls == []


def test_input_trimmed_and_lowercased(monkeypatch):
    calls = []
    api_returns(monkeypatch, "/əˈplaɪ.əns/", calls)
    assert lookup_ipa("  Appliance ") == "/əˈplaɪ.əns/"
    assert calls[0].endswith("/appliance")


def test_unknown_returns_none(monkeypatch):
    api_fails(monkeypatch)
    assert lookup_ipa("qwzxkj") is None


def test_empty_returns_none():
    assert lookup_ipa("   ") is None


def test_api_text_without_slashes_gets_wrapped(monkeypatch):
    api_returns(monkeypatch, "ˈskɛ.dʒu.əl")
    assert lookup_ipa("schedule") == "/ˈskɛ.dʒu.əl/"


@pytest.mark.parametrize("text,expected", [
    ("In order to Vo", "/ɪn ˈɔrdər tɪ/"),
    ("Tend to Vo", "/tɛnd tɪ/"),
    ("Help sb do sth", "/hɛlp du/"),
    ("Be + Adj", "/bi/"),
    ("Find + N + Adj", "/faɪnd/"),
    ("Look forward to V-ing/N", "/lʊk ˈfɔrwərd tɪ/"),
])
def test_placeholders_are_dropped_before_lookup(monkeypatch, text, expected):
    api_fails(monkeypatch)
    assert lookup_ipa(text) == expected


def test_single_word_left_after_dropping_uses_api(monkeypatch):
    calls = []
    api_returns(monkeypatch, "/faɪnd/", calls)
    assert lookup_ipa("Find + N + Adj") == "/faɪnd/"
    assert calls[0].endswith("/find")


@pytest.mark.parametrize("text", ["N + Adj", "sb/sth", "1990", "+"])
def test_only_placeholders_or_digits_return_none(monkeypatch, text):
    api_fails(monkeypatch)
    assert lookup_ipa(text) is None


def test_cli_prints_vietnamese_on_non_utf8_stdout():
    import os
    import subprocess
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    env = dict(os.environ, PYTHONIOENCODING="cp1252")
    r = subprocess.run([sys.executable, str(root / "ipa.py")], capture_output=True, env=env, cwd=root)
    assert b"UnicodeEncodeError" not in r.stderr
