# Phân tích và thiết kế: lô thuốc Pharmacity

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem lô theo hạn dùng** | Không cần nhập thêm | Danh sách các lô dạng `<mã> \| <tên> \| <YYYY-MM-DD>` sắp theo hạn dùng tăng dần; cùng hạn theo mã nhỏ trước (Bẫy 3). Danh sách gốc trong kho giữ nguyên. | Kho rỗng: không in dòng nào. |
| **2. Nhập lô mới** | `code` (`str`), `drug` (`str`), `date_text` (`str`: `YYYY-MM-DD`) | `Đã nhập lô <MÃ_LÔ>` (mã viết hoa, bỏ khoảng trắng hai đầu). | Mã trống: `Lỗi: Mã lô không được để trống`. Tên trống: `Lỗi: Tên thuốc không được để trống`. Mã trùng kể cả viết thường `l02` (Bẫy 2): `Lỗi: Mã lô đã có: <MÃ>` (kho không đổi). Ngày sai dạng (`2027-1-10`, `10/01/2027`, tháng 13, ngày 32, năm 2019, chữ, rỗng — Bẫy 1): `Lỗi: Ngày phải có dạng YYYY-MM-DD hợp lệ`. |
| **3. Xuất lô hết hạn trước** | Không cần nhập thêm | `Xuất lô <mã> (<tên>, hạn <YYYY-MM-DD>)` — lấy ra lô có hạn sớm nhất (cùng hạn lấy mã nhỏ hơn — Bẫy 3). | Kho trống (Bẫy 4): `Lỗi: Kho trống`. |
| **4. Lô đã hết hạn tính đến ngày** | `today_text` (`str`: `YYYY-MM-DD`) | Danh sách các lô có `hạn dùng < today_text` đã xếp theo hạn dùng (lô hết hạn đúng ngày kiểm tra **chưa** tính là hết hạn — Bẫy 4). | Không có lô nào trước ngày đó: `Không có lô hết hạn`. Ngày sai dạng: `Lỗi: Ngày phải có dạng YYYY-MM-DD hợp lệ`. |
| **5. Thoát** | Chọn `5` (`str`) | `Còn <số_lô> lô trong kho. Tạm biệt!` rồi dừng vòng lặp. | Không có lỗi. |
| **Chọn menu sai** | Chuỗi khác `"1"`..`"5"` | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo danh sách lô ban đầu `lots = make_lots()` (`list` các `[mã, tên, hạn dùng]`).
2. Lặp vô hạn:
   - In menu chính `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Bọc xử lý trong `try ... except ValueError as error:` để mọi lỗi dữ liệu in `Lỗi: {error}` và quay lại menu, không làm dừng chương trình.
   - Rẽ nhánh theo `choice`:
     - `"1"`: gọi `sort_by_expiry(lots)` (Insertion sort trên bản chép) và in bằng `show_lots(...)`.
     - `"2"`: đọc `code`, `drug`, `date_text` -> gọi `add_lot(lots, code, drug, date_text)` -> in `Đã nhập lô ...`.
     - `"3"`: gọi `next_to_sell(lots)` -> in thông tin lô vừa xuất.
     - `"4"`: đọc `today_text` -> gọi `expired(lots, today_text)` -> nếu có thì `show_lots`, ngược lại in `Không có lô hết hạn`.
     - `"5"`: in số lô còn lại và `break`.
     - Khác: in thông báo lựa chọn không hợp lệ.

## 3. So sánh ngày dạng chuỗi

- **Vì sao chuỗi `YYYY-MM-DD` so sánh như chuỗi (`<`, `>`) cũng đúng thứ tự ngày:**
  - Theo bảng mã ASCII/Unicode, các chữ số `'0'`..`'9'` tăng dần liên tiếp (`48`..`57`).
  - Định dạng `YYYY-MM-DD` đặt thành phần có trọng số **lớn nhất trước, nhỏ nhất sau** (Năm 4 chữ số -> Tháng 2 chữ số có số 0 đứng đầu -> Ngày 2 chữ số có số 0 đứng đầu) và cùng độ dài cố định 10 ký tự. Khi so sánh từ trái sang phải từng ký tự, khác biệt đầu tiên ở năm quyết định ngay thứ tự; bằng năm thì xét tháng; bằng tháng thì xét ngày.
- **Vì sao `DD/MM/YYYY` không so sánh như chuỗi được:**
  - Vì `DD/MM/YYYY` đặt **ngày** (trọng số nhỏ nhất) ở đầu chuỗi.
  - **Ví dụ:** `"01/12/2026" < "15/03/2026"` trả về **`True`** khi so chuỗi vì `'0' < '1'` ở ký tự đầu tiên, dù thực tế ngày `01/12/2026` (tháng 12) **sau** ngày `15/03/2026` (tháng 3) tới gần 9 tháng. Với `YYYY-MM-DD`, `"2026-12-01" > "2026-03-15"` cho kết quả đúng tuyệt đối.

## 4. Insertion sort: giải thuật, lưu đồ, số phép so sánh

- **Các bước giải thuật `sort_by_expiry(lots)`:**
  - **B1:** Tạo bản chép `copied = [lot[:] for lot in lots]` để không làm thay đổi danh sách gốc `lots`.
  - **B2:** Lặp `i` từ `1` đến `len(copied) - 1`:
    - Giữ `key_lot = copied[i]`, đặt `j = i - 1`.
    - Khi `j >= 0` và khóa `(copied[j][2], copied[j][0]) > (key_lot[2], key_lot[0])`: dịch `copied[j]` sang phải (`copied[j + 1] = copied[j]`) và giảm `j -= 1`.
    - Chèn `copied[j + 1] = key_lot`.
  - **B3:** Trả về `copied`.

- **Lưu đồ Insertion sort:**
  ```mermaid
  flowchart TD
      A["Bắt đầu: tạo bản chép copied từ lots"] --> B["i = 1"]
      B --> C{"i < len(copied)?"}
      C -- "Không" --> D["Trả về copied"]
      C -- "Có" --> E["key_lot = copied[i], j = i - 1"]
      E --> F{"j >= 0 và key(copied[j]) > key(key_lot)?"}
      F -- "Có" --> G["copied[j + 1] = copied[j]; j = j - 1"]
      G --> F
      F -- "Không" --> H["copied[j + 1] = key_lot; i = i + 1"]
      H --> C
  ```

- **Số phép so sánh khóa giữa 2 lô (với $n$ lô):**
  - **Danh sách đã xếp sẵn:** Mỗi bước `i` từ `1..n-1` chỉ so sánh đúng **1 lần** với `copied[i - 1]` rồi dừng vòng `while` -> tốn **$n - 1$ phép so sánh** ($O(n)$).
  - **Danh sách gần xếp xong (Bẫy 5: 3.000 lô đã xếp + 1 lô cuối lệch về gần đầu):** 2.999 lô đầu đã đúng thứ tự nên tốn `2.999` phép so sánh; lô cuối cùng (`L99999`) dịch tối đa `~3.000` bước -> tổng khoảng **$6.000$ phép so sánh** ($O(n)$), chạy xong chỉ trong vài mili-giây (`< 1s`).
  - **Danh sách xếp ngược hoàn toàn:** Phần tử thứ `i` phải so và dịch qua toàn bộ `i` phần tử trước nó -> tốn $1 + 2 + \dots + (n - 1) = \dfrac{n(n - 1)}{2}$ phép so sánh ($O(n^2)$).
