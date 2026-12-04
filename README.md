# Tool tạo bộ flashcard từ vựng

Web tool mở bằng trình duyệt: chạy trên máy của bạn, hoặc deploy lên [Render](https://render.com) để người khác dùng qua link. Bạn nhập **Từ mới**, **Type** (loại từ), **Ý nghĩa**, tool tự tạo phiên âm **IPA** và xuất ra một file HTML học từ vựng có giao diện giống file `Từ vựng Ms. Giang - 2511.html` (5 mục: Thẻ ghi nhớ, Nối từ, Xếp chữ, Nghe gõ, Dịch Anh).

## Cài đặt

Chỉ cần làm một lần.

### Windows

1. Cài **Python 3.10 trở lên** từ <https://www.python.org/downloads/>. Ở màn hình cài đặt đầu tiên, **tick ô "Add python.exe to PATH"**.
2. Mở **Command Prompt** (cmd), chuyển vào thư mục project:
   ```bat
   cd đường\dẫn\tới\English-vocabulary-flashcards
   ```
3. Tạo môi trường ảo và cài thư viện:
   ```bat
   py -m venv .venv
   .venv\Scripts\pip install -r requirements.txt
   ```

### Linux / macOS

```bash
cd English-vocabulary-flashcards
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

> Trên Ubuntu không cài được bằng `pip install` vào Python hệ thống (lỗi `externally-managed-environment`), nên luôn dùng `.venv` như trên.

### Bộ gõ tiếng Việt

Ô **Ý nghĩa** cần gõ tiếng Việt.

- **Windows:** cài **Unikey** tại <https://www.unikey.org/>. Trong Unikey chọn **Bảng mã: Unicode**, **Kiểu gõ: Telex** (hoặc VNI), bật chế độ tiếng Việt (biểu tượng chữ **V**). Phím tắt chuyển Anh/Việt mặc định: `Ctrl + Shift`.
- **Linux (Ubuntu):** cài `ibus-bamboo` hoặc `ibus-unikey`, rồi thêm bộ gõ Vietnamese trong Settings → Keyboard.

Nếu gõ bị lỗi dấu trong trình duyệt, thử tắt rồi bật lại bộ gõ hoặc đổi sang Chrome/Edge.

## Sử dụng

1. Chạy tool:
   - Windows: `.venv\Scripts\python app.py`
   - Linux/macOS: `.venv/bin/python app.py`

   Trình duyệt sẽ tự mở trang `http://127.0.0.1:5000`. Nếu không tự mở, hãy copy địa chỉ đó vào trình duyệt. **Giữ cửa sổ terminal mở** trong lúc dùng; tắt tool bằng `Ctrl + C`.

2. Nhập **File name**, ví dụ `Từ vựng Ms. Giang - 0112` (không cần gõ `.html`).
3. **Cách nhanh — dán cả danh sách:** copy các dòng từ Excel / Google Sheets rồi dán vào ô **Dán danh sách từ**. Mỗi dòng một từ, các cột theo thứ tự:

   | Từ mới | Type | IPA (để trống được) | Ý nghĩa |
   |---|---|---|---|
   | Associate | Danh từ, Động từ | | Kết nối; Cộng sự |

   Bấm **Review**: các dòng được đổ vào bảng (dùng lại hàng trống trước) rồi tạo IPA luôn. Lưu ý:
   - Dòng tiêu đề (`Từ mới`…) và dòng trống được bỏ qua.
   - Type viết hoa/thường đều được, nhiều loại cách nhau bằng dấu phẩy. Type không nằm trong danh sách (ví dụ "Giới từ") sẽ được báo lại để bạn chọn tay.
   - Nếu cột IPA có sẵn giá trị, tool giữ nguyên IPA đó.
   - Có thể gõ tay thay cho copy: các cột cách nhau bằng phím `Tab` (hoặc từ 2 dấu cách trở lên).

   **Hoặc nhập từng từ:** **Từ mới**, chọn **Type** (chọn được nhiều loại, ví dụ "Danh từ, Động từ"), **Ý nghĩa**.
   - Bấm **+ Thêm mới** để thêm một hàng. Nhấn `Enter` ở ô Ý nghĩa của hàng cuối cũng thêm hàng mới.
   - Bấm **✕** để xoá hàng (xoá được cả hàng cuối cùng). Hàng để trống hoàn toàn sẽ được bỏ qua.
   - Bấm **Xóa tất cả** để xoá toàn bộ bảng, ví dụ khi dán nhầm danh sách (tool hỏi xác nhận trước khi xoá).
4. Bấm **Review**: tool tạo IPA cho mọi từ và hiện cột IPA (sửa được).
   - Hàng **tô đỏ** là từ chưa tìm được IPA → tự nhập phiên âm vào ô IPA, ví dụ `/faɪnd/`.
   - Nếu sửa "Từ mới" sau khi Review, IPA của hàng đó bị xoá: bấm Review lại hoặc nhập tay.
5. Bấm **Submit**. Nếu còn thiếu thông tin, tool báo đúng hàng nào thiếu gì. Nếu thành công, trình duyệt **tải file HTML về máy** (thường vào thư mục Downloads). Mở file đó bằng trình duyệt để học. Tool không lưu file nào trên server.

Nếu đóng tab khi còn dữ liệu chưa Submit, trình duyệt sẽ hỏi xác nhận rời trang. Dữ liệu chưa Submit **không được lưu lại**.

### IPA được lấy từ đâu?

1. [Free Dictionary API](https://dictionaryapi.dev/) (cần Internet, chỉ cho từ đơn). Kiểu phiên âm có dấu chấm tách âm tiết, ví dụ `/əˈplaɪ.əns/`.
2. Thư viện `eng_to_ipa` (từ điển CMU, giọng Mỹ, chạy offline). Dùng cho cụm từ và khi không có Internet.
3. Không có ở cả hai nguồn → để trống, bạn nhập tay. Thường gặp với từ hiếm hoặc tên riêng.

Với mẫu cấu trúc, các ký hiệu `Vo`, `V-ing`, `N`, `Adj`, `Adv`, `sb`, `sth`, `+`… được bỏ qua, chỉ phiên âm các từ thật: `In order to Vo` → `/ɪn ˈɔrdər tɪ/`, `Find + N + Adj` → `/faɪnd/`.

IPA tự động có thể chưa chuẩn (ví dụ "to" trong cụm từ có thể ra `tɪ`), nên hãy xem lại cột IPA trước khi Submit.

### Tra IPA nhanh từ dòng lệnh

```bash
.venv/bin/python ipa.py schedule "take it for granted"
```
(Windows: `.venv\Scripts\python ipa.py schedule "take it for granted"`)

## Cấu trúc thư mục

| Đường dẫn | Vai trò |
|---|---|
| `app.py` | Chạy web tool (Flask) |
| `static/index.html` | Giao diện nhập liệu |
| `ipa_lookup.py` | Tra IPA |
| `generator.py` | Tạo file HTML từ template |
| `templates/flashcard_template.html` | Template giao diện học (bản sao file mẫu). Sửa file này nếu muốn đổi giao diện cho các file xuất sau |
| `render.yaml` | Cấu hình deploy lên Render |
| `tests/` | Test tự động: `.venv/bin/pytest` |

## Xử lý lỗi thường gặp

| Lỗi | Cách sửa |
|---|---|
| `ModuleNotFoundError: No module named 'flask'` (hoặc module khác) | Bạn đang chạy bằng Python hệ thống. Chạy bằng `.venv/bin/python` (Windows: `.venv\Scripts\python`), hoặc cài lại theo mục Cài đặt |
| `'py' is not recognized` / `'python' is not recognized` (Windows) | Python chưa được thêm vào PATH: cài lại Python và tick "Add python.exe to PATH" |
| `Address already in use` / port 5000 bị chiếm | Tool đang chạy ở cửa sổ khác; tắt cửa sổ đó, hoặc chạy ở cổng khác: `PORT=5001 python app.py` (Windows: `set PORT=5001` rồi chạy) |
| Trang báo "Kiểm tra kết nối mạng rồi thử lại" | Chạy trên máy: cửa sổ terminal chạy `app.py` đã bị tắt, chạy lại. Trên Render: app đang khởi động lại sau khi "ngủ", đợi khoảng 1 phút rồi tải lại trang |
| Nhiều từ không có IPA | Có thể mất Internet; tool vẫn dùng được từ điển offline, phần còn lại nhập tay |

## Deploy lên Render (miễn phí)

Sau khi deploy, mọi người dùng tool qua link dạng `https://vocab-flashcards-xxxx.onrender.com`, không cần cài gì.

**Chuẩn bị:** code đã được push lên GitHub (repo private cũng được), và bạn đã có tài khoản Render.

1. Vào <https://dashboard.render.com> → **New +** → **Blueprint**.
2. Kết nối tài khoản GitHub (lần đầu), chọn repo `English-vocabulary-flashcards` → **Connect**.
3. Render đọc file `render.yaml` và hiện service `vocab-flashcards`. Ở ô **APP_PASSWORD**, nhập mật khẩu bạn muốn dùng để vào tool (nên đặt, vì link Render ai cũng mở được). Để trống nếu không cần mật khẩu.
4. Bấm **Deploy Blueprint**, đợi vài phút đến khi trạng thái là **Live**.
5. Mở service → copy link `https://….onrender.com` ở đầu trang. Đó là link gửi cho người dùng (có thể dán vào bài viết WordPress).

Khi mở link, trình duyệt hiện hộp đăng nhập: **ô tên người dùng nhập gì cũng được**, ô mật khẩu nhập đúng `APP_PASSWORD`.

**Cập nhật tool:** mỗi lần push code mới lên nhánh `main`, Render tự deploy lại.

**Đổi mật khẩu:** Render dashboard → service → **Environment** → sửa `APP_PASSWORD` → **Save Changes** (Render tự khởi động lại).

**Lưu ý gói Free:**
- App "ngủ" sau khoảng 15 phút không có ai dùng; người vào đầu tiên sau đó phải đợi khoảng 1 phút.
- Nếu muốn dùng server riêng thay cho Render: trên server Linux chạy `gunicorn app:app --bind 0.0.0.0:8000` (đặt `APP_PASSWORD` trong biến môi trường), mở cổng 8000 trên firewall.
