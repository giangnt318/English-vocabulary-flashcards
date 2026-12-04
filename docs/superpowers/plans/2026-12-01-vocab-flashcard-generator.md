# Vocab Flashcard Generator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Local Flask web tool: enter vocabulary rows (word, type, meaning), Review auto-generates editable IPA, Submit writes a flashcard HTML file built from the existing template.

**Architecture:** Three Python modules with one job each — `ipa_lookup.py` (IPA sources), `generator.py` (filename validation + template rendering + writing), `app.py` (Flask routes, JSON API). One static page `static/index.html` with inline CSS/JS holds the whole UI. The flashcard template is a verbatim copy of the sample file; only its `const vocabData = [...]` array is replaced.

**Tech Stack:** Python 3.8+, Flask, requests, eng_to_ipa, pytest. Vanilla HTML/CSS/JS (no build step).

**Spec:** `docs/superpowers/specs/2026-12-01-vocab-flashcard-generator-design.md`

Project root for all paths below: `English-vocabulary-flashcards/` (git repo root is its parent, `3.Projects/`). Run all commands from the project root.

## Global Constraints

- Must run on Linux and Windows with only Python + `pip install -r requirements.txt`; no espeak / phonemizer.
- Type options, exact strings and order: `Danh từ`, `Động từ`, `Tính từ`, `Trạng từ`, `Cụm động từ`, `Cụm Danh từ`, `Cụm Tính/ Trạng từ`. Multiple selected → joined with `", "`.
- IPA order: Free Dictionary API (single words only) → `eng_to_ipa` (reject if result contains `*`) → empty. Result wrapped as `/…/`.
- Output: `output/<name>.html`; `.html` appended unless already present; reject `\ / : * ? " < > |` and empty names; existing file → ask before overwrite.
- Output file is the template with only the `vocabData` array replaced; each item `{ id, word, type, mean, ipa }`, ids from 1.
- UI text is Vietnamese; labels: `File name`, `Từ mới`, `Type`, `Ý nghĩa`, `IPA`, buttons `Thêm mới`, `Review`, `Submit`.
- Git: the parent repo has many unrelated modified files — always `git add` explicit paths, never `git add -A` / `.`. Work on branch `feat/vocab-generator`.

## Review Focus

- Free Dictionary API offline / timeout / 404 → silently fall back to `eng_to_ipa`, never a 500 (test in Task 1).
- Capitalised or padded input (`"  Appliance "`) → looked up as `appliance`; `word` stored trimmed (tests in Task 1 and Task 2).
- Meaning or word containing `"`, `\`, or `</script>` → output JS still parses and 5 sections still work (test in Task 2).
- Vietnamese filename with spaces and dots (`Từ vựng Ms. Giang - 0112`) or already ending in `.html` → accepted, no double extension (test in Task 2).
- Template-style entries like `Find + N + Adj` → no IPA found → row flagged for manual input rather than garbage IPA (test in Task 1).

---

### Task 1: IPA lookup module + dependency cleanup

**Files:**
- Create: `ipa_lookup.py`
- Modify: `ipa.py` (becomes a thin CLI), `requirements.txt`
- Test: `tests/test_ipa_lookup.py`

**Interfaces:**
- Produces: `lookup_ipa(text: str) -> str | None` — trimmed/lowercased lookup; returns `"/…/"` or `None`.
- Produces (internal, testable): `ipa_from_api(word: str) -> str | None` (returns text as the API gives it, e.g. `"/ˈskɛ.dʒu.əl/"`), `ipa_from_cmu(text: str) -> str | None` (raw `eng_to_ipa.convert`, `None` if `*` in result or empty).

- [ ] **Step 0: Branch and dependencies**

```bash
git checkout -b feat/vocab-generator
```
`requirements.txt` → `requests==2.34.2`, `eng_to_ipa==0.0.2`, `flask` (pin the version pip installs), `pytest` (pinned likewise). Remove `phonemizer`. Run `.venv/bin/pip install -r requirements.txt`.

- [ ] **Step 1: Write failing tests** (mock `requests.get` with `monkeypatch`; no real network in tests)

```python
def test_api_result_used_first(monkeypatch):      # API returns phonetics text "/ˈskɛ.dʒu.əl/"
    assert lookup_ipa("schedule") == "/ˈskɛ.dʒu.əl/"
def test_api_failure_falls_back_to_cmu(monkeypatch):  # requests.get raises requests.ConnectionError
    assert lookup_ipa("schedule") == "/ˈskɛʤʊl/"
def test_api_404_falls_back_to_cmu(monkeypatch):  # status_code 404
    assert lookup_ipa("schedule") == "/ˈskɛʤʊl/"
def test_phrase_skips_api_and_uses_cmu(monkeypatch):  # assert requests.get NOT called
    assert lookup_ipa("take it for granted") == "/teɪk ɪt fər ˈgrænɪd/"
def test_input_trimmed_and_lowercased(monkeypatch):   # API mock asserts URL ends with "/appliance"
    lookup_ipa("  Appliance ")
def test_unknown_returns_none(monkeypatch):       # API fails
    assert lookup_ipa("Find + N + Adj") is None
    assert lookup_ipa("qwzxkj") is None
def test_empty_returns_none():
    assert lookup_ipa("   ") is None
def test_api_text_without_slashes_gets_wrapped(monkeypatch):  # API text "ˈskɛ.dʒu.əl"
    assert lookup_ipa("schedule") == "/ˈskɛ.dʒu.əl/"
```

- [ ] **Step 2: Run** `.venv/bin/pytest tests/test_ipa_lookup.py -v` → FAIL (module missing).

- [ ] **Step 3: Implement `ipa_lookup.py`.** API call: `GET https://api.dictionaryapi.dev/api/v2/entries/en/{word}`, timeout 5 s, first non-empty `phonetics[].text`; catch `requests.RequestException` and `ValueError` (bad JSON). Normalise any result to exactly one leading and one trailing `/`. Rewrite `ipa.py` as `python ipa.py <word> [<word> ...]` printing `word: ipa` via `lookup_ipa`.

- [ ] **Step 4: Run** tests → PASS. Smoke: `.venv/bin/python ipa.py schedule "take it for granted"` prints two IPAs.

- [ ] **Step 5: Commit** `git add English-vocabulary-flashcards/ipa_lookup.py English-vocabulary-flashcards/ipa.py English-vocabulary-flashcards/requirements.txt English-vocabulary-flashcards/tests/ English-vocabulary-flashcards/.gitignore` → `feat(vocab): IPA lookup with dictionary API and CMU fallback`.

---

### Task 2: Generator (filename validation, template rendering, writing)

**Files:**
- Create: `generator.py`, `templates/flashcard_template.html` (byte-for-byte copy of `Từ vựng Ms. Giang - 2411.html`)
- Test: `tests/test_generator.py`

**Interfaces:**
- Consumes: nothing from Task 1.
- Produces:
  - `TYPE_OPTIONS: list[str]` — the 7 strings from Global Constraints, in order.
  - `normalize_filename(name: str) -> str` — trims, appends `.html` if missing (case-insensitive check); raises `ValueError("…")` (Vietnamese message) for empty or invalid chars.
  - `render_html(template: str, rows: list[dict]) -> str` — rows have keys `word, type, mean, ipa`; replaces the `const vocabData = [ … ];` block (regex, DOTALL, non-greedy, must match exactly once else `ValueError`).
  - `write_output(name: str, rows: list[dict], overwrite: bool = False, out_dir: Path = OUTPUT_DIR) -> Path` — raises `FileExistsError` if exists and not overwrite; creates `out_dir`.
  - `OUTPUT_DIR = Path(__file__).parent / "output"`, `TEMPLATE_PATH = Path(__file__).parent / "templates" / "flashcard_template.html"`; read/write UTF-8 (template starts with a BOM — keep it as-is in output; read with `encoding="utf-8"` not `utf-8-sig`).

- [ ] **Step 1: Write failing tests**

```python
def test_filename_appends_html():            assert normalize_filename("Từ vựng Ms. Giang - 0112") == "Từ vựng Ms. Giang - 0112.html"
def test_filename_keeps_existing_ext():      assert normalize_filename(" bai1.HTML ") == "bai1.HTML"
@pytest.mark.parametrize("bad", ["", "   ", "a/b", "a\\b", "a:b", "a*b", "a?b", 'a"b', "a<b", "a>b", "a|b"])
def test_filename_rejects_invalid(bad):      with pytest.raises(ValueError): normalize_filename(bad)

def test_render_replaces_only_vocab(tmp_path):
    # rows: [{"word":" Postpone ","type":"Động từ","mean":"Hoãn","ipa":"/poʊstˈpoʊn/"}, {"word":"Paddle","type":"Danh từ, Động từ","mean":"Mái chèo; Chèo thuyền","ipa":"/ˈpæd.əl/"}]
    # assert: "Appliance" not in out; out has id 1 and 2; word stored as "Postpone" (trimmed);
    # text before "const vocabData" and after its "];" identical to template.
def test_render_escapes_js_breakers():
    # mean = 'say "hi" \\ </script>' → extract the array literal from output, parse with json.loads
    # after converting the JS objects (generator emits JSON-compatible objects: quoted keys allowed) and
    # assert round-trip equality; assert "</script>" appears exactly once in output (the template's own).
def test_write_output_and_overwrite(tmp_path):
    # first write ok; second raises FileExistsError; overwrite=True ok.
def test_render_on_real_template():          # uses TEMPLATE_PATH; out contains 'id: 1' or '"id": 1' and still contains "function getBadgeClass"
```

- [ ] **Step 2: Run** `.venv/bin/pytest tests/test_generator.py -v` → FAIL.

- [ ] **Step 3: Implement `generator.py`.** Emit each item as `json.dumps(item, ensure_ascii=False)` then replace `</` with `<\/` so no string can close the `<script>`; one item per line, indented 6 spaces, joined by `,\n`. Copy the template file with `cp`.

- [ ] **Step 4: Run** tests → PASS.

- [ ] **Step 5: Commit** generator, template, tests → `feat(vocab): render flashcard HTML from template`.

---

### Task 3: Flask app (API + page) and README

**Files:**
- Create: `app.py`, `static/index.html`
- Modify: `README.md`, `.gitignore` (add `output/`)
- Test: `tests/test_app.py`

**Interfaces:**
- Consumes: `lookup_ipa` (Task 1); `TYPE_OPTIONS`, `normalize_filename`, `write_output` (Task 2).
- Produces (HTTP, JSON):
  - `GET /` → `static/index.html`.
  - `GET /api/types` → `{"types": TYPE_OPTIONS}`.
  - `POST /api/review` `{"words": ["Postpone", ...]}` → `{"ipas": ["/…/" | null, ...]}` same length/order.
  - `POST /api/submit` `{"filename": str, "overwrite": bool, "rows": [{"word","types": [str], "mean","ipa"}]}` →
    `200 {"path": "<absolute path>"}` | `400 {"errors": [{"row": int|null, "message": str}]}` (row is 1-based; null for filename) | `409 {"exists": true, "filename": str}`.
  - `create_app() -> Flask`; `__main__` runs on `127.0.0.1:5000` and opens the browser with `webbrowser.open` via `threading.Timer(1, …)`.

- [ ] **Step 1: Write failing tests** (Flask test client; monkeypatch `app.lookup_ipa` and point output to `tmp_path`, e.g. `create_app(out_dir=tmp_path)`)

```python
def test_review_returns_ipas_in_order():     # lookup mocked: {"a": "/a/", "b": None} → {"ipas": ["/a/", None]}
def test_submit_ok_writes_file():            # 200, file exists in tmp_path, contains "Hoãn"
def test_submit_joins_types():               # types ["Danh từ","Động từ"] → file contains "Danh từ, Động từ"
def test_submit_missing_fields_lists_rows(): # row 2 missing ipa, row 3 empty types → 400, errors rows == [2, 3]
def test_submit_rejects_unknown_type():      # types ["Giới từ"] → 400
def test_submit_bad_filename():              # "a/b" → 400 with row None
def test_submit_no_rows():                   # rows [] → 400
def test_submit_existing_needs_overwrite():  # second submit → 409; with overwrite true → 200
```

- [ ] **Step 2: Run** `.venv/bin/pytest tests/test_app.py -v` → FAIL.

- [ ] **Step 3: Implement `app.py`.** Validate every row (all four fields non-blank after trim, each type in `TYPE_OPTIONS`), collect all errors before responding.

- [ ] **Step 4: Run** `.venv/bin/pytest -v` → all PASS.

- [ ] **Step 5: Build `static/index.html`** (inline CSS/JS; reuse the template's palette `--navy #0c2461`, `--red #ff4757`, Times New Roman, so it feels like the same product). Behaviour:
  - Load types from `/api/types`. Start with 1 empty row. `Thêm mới` appends a row and focuses its `Từ mới`. Each row: `#`, `Từ mới`, `Type` (dropdown button opening a checkbox list; button shows the joined selection), `Ý nghĩa`, `IPA` (text input, hidden column until first Review), delete button (disabled when only 1 row).
  - `Review`: disable button + show "Đang tạo IPA…"; send only rows with non-empty word; fill IPA; rows whose IPA is empty get a red border and the message "Chưa có IPA – vui lòng nhập tay". Manually typed IPA clears the red state. Editing `Từ mới` after Review clears that row's IPA.
  - `Submit`: client-side check first (same rules as server), highlight offending rows and show a Vietnamese summary; on 409 `confirm("File … đã tồn tại. Ghi đè?")` then resend with `overwrite: true`; on 200 show the saved path. If IPA was never reviewed, message tells user to bấm Review.
  - Dirty flag: set on any input/change/add/delete; cleared after successful Submit. `beforeunload` → `e.preventDefault(); e.returnValue = ''` only when dirty.

- [ ] **Step 6: Manual browser check** (`.venv/bin/python app.py`): add 3 rows (`Postpone` / `Be related to` / `Find + N + Adj`), Review → third row red; type IPA manually; Submit with name `Test 0112` → `output/Test 0112.html` exists; open it and click through all 5 sections; Submit again → overwrite prompt; edit a field then close tab → browser leave-page prompt; type Vietnamese with the system IME in `Ý nghĩa`.

- [ ] **Step 7: README.** Rewrite for the new tool (Vietnamese): purpose; install on Windows (Python from python.org with "Add to PATH", `py -m venv .venv`, `.venv\Scripts\pip install -r requirements.txt`, run `.venv\Scripts\python app.py`) and Linux (existing commands); Unikey section (Windows: install Unikey, bảng mã Unicode, kiểu gõ Telex; Linux: ibus-unikey/ibus-bamboo); usage flow Thêm mới → Review → sửa IPA đỏ → Submit; output location; IPA sources and why some rows need manual input; `ipa.py` CLI; troubleshooting (port 5000 in use, no internet → only CMU, leave-page prompt). Drop the espeak instructions.

- [ ] **Step 8: Commit** app, static, README, .gitignore, tests → `feat(vocab): Flask UI to build flashcard files`.
