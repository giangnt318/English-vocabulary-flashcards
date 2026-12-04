"""Tool tạo bộ flashcard từ vựng (Flask).

- Chạy trên máy:  python app.py   -> tự mở http://127.0.0.1:5000
- Chạy trên server (Render): gunicorn app:app --bind 0.0.0.0:$PORT
- Đặt biến môi trường APP_PASSWORD để bắt buộc nhập mật khẩu khi vào tool.
"""
import hmac
import io
import os
import threading
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from flask import Flask, Response, jsonify, request, send_file, send_from_directory

from generator import TYPE_OPTIONS, build_html, normalize_filename
from ipa_lookup import lookup_ipa

BASE_DIR = Path(__file__).resolve().parent


def _row_errors(i, row):
    missing = []
    if not str(row.get("word", "")).strip():
        missing.append("Từ mới")
    types = row.get("types") or []
    if not types:
        missing.append("Type")
    if not str(row.get("mean", "")).strip():
        missing.append("Ý nghĩa")
    if not str(row.get("ipa", "")).strip():
        missing.append("IPA")
    errors = []
    if missing:
        errors.append({"row": i, "message": f"Hàng {i}: thiếu {', '.join(missing)}"})
    unknown = [t for t in types if t not in TYPE_OPTIONS]
    if unknown:
        errors.append({"row": i, "message": f"Hàng {i}: Type không hợp lệ: {', '.join(unknown)}"})
    return errors


def create_app() -> Flask:
    app = Flask(__name__, static_folder=str(BASE_DIR / "static"))
    app.json.ensure_ascii = False
    password = os.environ.get("APP_PASSWORD", "")

    @app.before_request
    def require_password():
        if not password or request.path == "/healthz":
            return None
        auth = request.authorization
        given = (auth.password or "") if auth else ""
        if hmac.compare_digest(given.encode("utf-8"), password.encode("utf-8")):
            return None
        return Response("Cần mật khẩu để dùng tool.", 401,
                        {"WWW-Authenticate": 'Basic realm="Vocab tool", charset="UTF-8"'})

    @app.get("/healthz")
    def healthz():
        return "ok"

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/api/types")
    def types():
        return jsonify(types=TYPE_OPTIONS)

    @app.post("/api/review")
    def review():
        words = (request.get_json(silent=True) or {}).get("words") or []
        with ThreadPoolExecutor(max_workers=8) as pool:
            ipas = list(pool.map(lambda w: lookup_ipa(str(w)), words))
        return jsonify(ipas=ipas)

    @app.post("/api/submit")
    def submit():
        data = request.get_json(silent=True) or {}
        rows = data.get("rows") or []
        errors = []
        try:
            filename = normalize_filename(str(data.get("filename", "")))
        except ValueError as e:
            errors.append({"row": None, "message": str(e)})
        if not rows:
            errors.append({"row": None, "message": "Chưa có từ vựng nào."})
        for i, row in enumerate(rows, start=1):
            errors.extend(_row_errors(i, row))
        if errors:
            return jsonify(errors=errors), 400

        clean = [{"word": r["word"], "type": ", ".join(r["types"]),
                  "mean": r["mean"], "ipa": r["ipa"]} for r in rows]
        html = build_html(clean).encode("utf-8")
        return send_file(io.BytesIO(html), mimetype="text/html", as_attachment=True,
                         download_name=filename)

    return app


# Dùng cho gunicorn: `gunicorn app:app`
app = create_app()


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):  # Windows: tránh lỗi in tiếng Việt khi chạy trong IDE
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    host, port = "127.0.0.1", int(os.environ.get("PORT", 5000))
    url = f"http://{host}:{port}"
    print(f"Đang chạy tại {url}  (Ctrl+C để dừng)")
    threading.Timer(1, lambda: webbrowser.open(url)).start()
    app.run(host=host, port=port)
