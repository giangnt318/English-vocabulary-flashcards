# Tool tạo file flashcard từ vựng — Thiết kế

Ngày: 2026-12-01

## Mục đích

Hiện tại mỗi bộ flashcard (ví dụ `Từ vựng Ms. Giang - 2411.html`) phải tự viết mảng `vocabData` bằng tay, kể cả phiên âm IPA. Tool này cho phép chỉ cần nhập từ, loại từ, nghĩa; IPA được tự tạo; xuất ra file HTML có giao diện và 5 mục học y hệt file mẫu.

## Mục tiêu / Không làm

- **Mục tiêu:** nhập nhiều từ trên một màn hình → Review IPA → Submit ra 1 file HTML. Chạy được trên Linux và Windows.
- **Không làm:** tự dịch nghĩa, tự đoán loại từ, sửa/mở lại file HTML đã xuất, ghi nối vào file cũ.
- **Không được xảy ra:** xuất file thiếu IPA hoặc IPA không khớp với từ; file xuất ra bị lỗi một trong 5 mục học.

## Ràng buộc

- Python 3.10+ (phiên bản tối thiểu của Flask 3.1 / requests 2.34 / pytest 9), chạy trong venv; trên Windows chỉ cần Python + `pip install -r requirements.txt` (không cài espeak).
- Gõ tiếng Việt bằng Unikey (Windows) / ibus (Linux) — giao diện chạy trên trình duyệt nên cả hai đều ổn.

## Các phương án đã cân nhắc

1. **Web chạy local bằng Flask** — *được chọn.* Bảng nhiều hàng, tô đỏ, dropdown chọn nhiều làm dễ; gõ tiếng Việt ổn định. Đổi lại phải cài thêm `flask` và dùng qua trình duyệt.
2. Cửa sổ Tkinter — không cần cài thêm, nhưng gõ tiếng Việt qua ibus trên Linux hay lỗi, không có sẵn dropdown chọn nhiều.
3. HTML thuần, không Python — loại vì trình duyệt không có nguồn IPA offline cho cụm từ.

## Thiết kế (đã thống nhất)

**Giao diện** (một trang):
- Ô **File name**.
- Bảng từ vựng, mỗi hàng: **Từ mới** (text), **Type** (chọn một hoặc nhiều trong: Danh từ, Động từ, Tính từ, Trạng từ, Cụm động từ, Cụm Danh từ, Cụm Tính/ Trạng từ), **Ý nghĩa** (text), **IPA** (hiện sau khi Review, sửa được), nút xóa hàng.
- Nút **Thêm mới**: mỗi lần bấm thêm 1 hàng trống.
- Nút **Review**: tạo IPA cho mọi hàng; hàng không có IPA tô đỏ để người dùng nhập tay.
- Nút **Submit**: xuất file; từ chối và chỉ rõ hàng lỗi nếu còn ô trống (Từ mới, Type, Ý nghĩa, IPA) hoặc thiếu File name.
- Sửa "Từ mới" sau Review → xóa IPA hàng đó, cần Review lại.
- Đóng/tải lại tab khi đang có dữ liệu chưa Submit → trình duyệt hiện hộp xác nhận rời trang (`beforeunload`). Nội dung hộp thoại do trình duyệt quyết định, không tùy chỉnh được chữ. Sau khi Submit thành công thì không cảnh báo nữa (cho đến khi sửa tiếp).

**Tạo IPA** (theo thứ tự, lấy nguồn đầu tiên có kết quả):
1. Free Dictionary API (chỉ từ đơn).
2. `eng_to_ipa` (offline, tra từng từ trong cụm; bỏ kết quả nếu có từ nào không có trong từ điển — dấu `*`).
3. Không có → để trống.
Kết quả bọc trong `/…/` giống file mẫu. Bỏ espeak/phonemizer.

**Xuất file:**
- Dùng file mẫu làm template; chỉ thay nội dung mảng `const vocabData = [ … ];`, phần còn lại giữ nguyên.
- Mỗi phần tử: `{ id, word, type, mean, ipa }`, `id` đánh từ 1; nhiều loại từ nối bằng `", "` (như `"Danh từ, Động từ"`) — hàm `getBadgeClass` của file mẫu đã xử lý được mọi loại trong danh sách.

## Quyết định của tôi (bạn có thể sửa)

- Template là bản sao file mẫu đặt ở `templates/flashcard_template.html`, để file mẫu gốc có đổi/xoá cũng không ảnh hưởng.
- File xuất vào thư mục `output/`, tự thêm đuôi `.html`; nếu trùng tên thì hỏi xác nhận ghi đè. Ký tự không hợp lệ trong tên file trên Windows (`\ / : * ? " < > |`) bị báo lỗi.
- Tiêu đề trong file xuất giữ nguyên như file mẫu.
- Chạy `python app.py` tự mở trình duyệt tại `http://127.0.0.1:5000`.
- Dữ liệu đang nhập không được lưu lại; chỉ có cảnh báo trước khi đóng tab (xem trên).
- README cập nhật: cài đặt trên Windows/Linux, cài Unikey (bảng mã Unicode), cách dùng.

## Để người làm tự quyết

Bố cục/CSS chi tiết của trang nhập liệu, cấu trúc code bên trong, cách escape chuỗi khi ghi vào JS.
