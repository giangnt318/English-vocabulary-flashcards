from urllib.parse import quote

import pytest

import app as app_module
from app import create_app

IPAS = {"a": "/a/", "b": None}


@pytest.fixture
def make_client(monkeypatch):
    monkeypatch.setattr(app_module, "lookup_ipa", lambda w: IPAS.get(w))

    def _make(password=None):
        if password is None:
            monkeypatch.delenv("APP_PASSWORD", raising=False)
        else:
            monkeypatch.setenv("APP_PASSWORD", password)
        flask_app = create_app()
        flask_app.testing = True
        return flask_app.test_client()
    return _make


@pytest.fixture
def client(make_client):
    return make_client()


def row(word="Postpone", types=("Động từ",), mean="Hoãn", ipa="/poʊstˈpoʊn/"):
    return {"word": word, "types": list(types), "mean": mean, "ipa": ipa}


def submit(client, rows, filename="bai 1"):
    return client.post("/api/submit", json={"filename": filename, "rows": rows})


def test_index_served(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Thêm mới" in r.get_data(as_text=True)


def test_types(client):
    assert client.get("/api/types").get_json()["types"][0] == "Danh từ"


def test_review_returns_ipas_in_order(client):
    r = client.post("/api/review", json={"words": ["a", "b"]})
    assert r.get_json() == {"ipas": ["/a/", None]}


def test_submit_returns_html_download(client):
    r = submit(client, [row()], filename="Từ vựng 0112")
    assert r.status_code == 200
    assert r.mimetype == "text/html"
    cd = r.headers["Content-Disposition"]
    assert cd.startswith("attachment")
    assert quote("Từ vựng 0112.html") in cd
    body = r.get_data(as_text=True)
    assert "Hoãn" in body and "function getBadgeClass" in body


def test_submit_does_not_write_to_disk(client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    submit(client, [row()])
    assert not (app_module.BASE_DIR / "output" / "bai 1.html").exists()
    assert list(tmp_path.iterdir()) == []


def test_submit_twice_same_name_ok(client):
    assert submit(client, [row()]).status_code == 200
    assert submit(client, [row()]).status_code == 200


def test_submit_joins_types(client):
    r = submit(client, [row(types=["Danh từ", "Động từ"])])
    assert '"type": "Danh từ, Động từ"' in r.get_data(as_text=True)


def test_submit_missing_fields_lists_rows(client):
    r = submit(client, [row(), row(ipa=" "), row(types=[])])
    assert r.status_code == 400
    assert [e["row"] for e in r.get_json()["errors"]] == [2, 3]


def test_submit_rejects_unknown_type(client):
    r = submit(client, [row(types=["Giới từ"])])
    assert r.status_code == 400
    assert r.get_json()["errors"][0]["row"] == 1


def test_submit_bad_filename(client):
    r = submit(client, [row()], filename="a/b")
    assert r.status_code == 400
    assert r.get_json()["errors"][0]["row"] is None


def test_submit_no_rows(client):
    assert submit(client, []).status_code == 400


def test_no_password_means_open(make_client):
    assert make_client().get("/").status_code == 200


def test_password_required_when_set(make_client):
    c = make_client("s3cret")
    r = c.get("/")
    assert r.status_code == 401
    assert r.headers["WWW-Authenticate"].startswith("Basic")
    assert c.post("/api/review", json={"words": ["a"]}).status_code == 401
    assert c.get("/", auth=("ai-cung-duoc", "wrong")).status_code == 401
    assert c.get("/", auth=("ai-cung-duoc", "s3cret")).status_code == 200


def test_module_level_app_for_gunicorn():
    assert app_module.app is not None


def test_healthz_open_even_with_password(make_client):
    r = make_client("s3cret").get("/healthz")
    assert r.status_code == 200
    assert r.get_data(as_text=True) == "ok"
