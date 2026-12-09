# Phân tích và thiết kế: tóm tắt lịch sử nạp tiền tự động

## 1. Input / Output

| Hàm | Đầu vào | Trả về khi hợp lệ | Bẫy dữ liệu |
|---|---|---|---|
| `compress(statuses)` | `statuses: list[str]` | List các tuple `(trạng thái chuẩn hóa, số lần liên tiếp)`, giữ đúng thứ tự. | List rỗng trả `[]`; chữ thường và khoảng trắng được chuẩn hóa; không sửa list đầu vào. |
| `longest_fail_streak(statuses)` | `statuses: list[str]` | Số nguyên là độ dài chuỗi `FAIL` liên tiếp dài nhất. | Không có `FAIL` hoặc list rỗng trả `0`; trạng thái viết thường hoặc thừa khoảng trắng vẫn được nhận ra là `FAIL`. |
| `summary(statuses)` | `statuses: list[str]` | Chuỗi các nhóm dạng `OK x2, FAIL x1, ...`. | List rỗng trả `Chưa có giao dịch`. Chuỗi `FAIL` dài nhất từ `3` trở lên nối cảnh báo. |

## 2. Ba câu hỏi kiểm tra cho `compress`

- **Trường hợp cơ sở:** Khi `statuses` rỗng, hàm trả `[]`.
- **Ghép kết quả nhỏ hơn:** Chuẩn hóa trạng thái đầu `status = clean(statuses[0])`, rồi nén phần còn lại `rest = compress(statuses[1:])`.
- **Tiến về cơ sở:** Mỗi lời gọi bỏ trạng thái đầu bằng `statuses[1:]`, nên phần còn lại ngắn dần cho đến khi rỗng.

Khi ghép hai trường hợp:

| Trường hợp | Cách ghép |
|---|---|
| Trùng trạng thái ở đầu `rest` | Tạo bản sao `new_rest = rest.copy()`, tăng số đếm trong nhóm đầu, trả bản sao này. |
| Khác trạng thái ở đầu `rest` | Tạo nhóm mới `(status, 1)` rồi ghép `[(status, 1)] + rest`. |

Vì `rest.copy()` hoặc `[(status, 1)] + rest` tạo list mới, phần kết quả của tầng dưới không bị sửa.

## 3. Chạy tay `compress(["OK", "ok", "FAIL"])`

| Tầng | Phần còn lại đã nén | Trạng thái đầu | Kết quả sau ghép |
|---|---|---|---|
| Gọi ngoài | `compress(["ok", "FAIL"])` | `"OK"` | `"OK"` ghép với kết quả dưới |
| Gọi tầng hai | `compress(["FAIL"])` | `"OK"` | `[("OK", 1), ("FAIL", 1)]` |
| Gọi tầng ba | `[]` | `"FAIL"` | `[("FAIL", 1)]` |
| Cơ sở | `[]` | — | `[]` |

Quay lui:

```text
compress([])             -> []
compress(["FAIL"])       -> [("FAIL", 1)]
compress(["ok", "FAIL"]) -> [("OK", 1), ("FAIL", 1)]
compress(["OK", "ok", "FAIL"]) -> [("OK", 2), ("FAIL", 1)]
```

`"OK"` ở hai phần tử đầu trùng nhau sau khi `clean`, nên số đếm ở nhóm đầu được tăng từ `1` lên `2`.

## 4. Cách tính chuỗi `FAIL`

`longest_fail_streak` duyệt lần lượt `statuses`, giữ `current` là độ dài chuỗi `FAIL` đang gặp và `longest` là chuỗi dài nhất đã thấy. Khi gặp trạng thái khác `FAIL`, đặt `current = 0`; cách này bắt chuỗi theo vị trí liền nhau và không nhầm chuỗi cách nhau.

Cách dựa trên `compress` cũng có thể dùng, nhưng cần thêm bước duyệt các nhóm. Cách trực tiếp ít bước hơn: chỉ duyệt một lần danh sách trạng thái, nên phù hợp để tính chuỗi dài nhất.

## 5. Lịch sử 504 và 1.100 dòng

Lịch sử 504 trạng thái hiện có thể nén thành ba nhóm.

Lịch sử 1.100 dòng không an toàn với đệ quy ở mức mặc định nếu không thay đổi giới hạn. Trong mã, `sys.setrecursionlimit(max(sys.getrecursionlimit(), len(statuses) + 100))` mở ngăn xếp đủ cho 1.100 lời gọi.

Cách thay thế Lesson 03 là chuyển sang một giải thuật lặp nếu không muốn chỉnh giới hạn đệ quy. Giải thuật lặp duyệt trạng thái một lần, tạo nhóm mới khi trạng thái thay đổi.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi tính tay | Kết quả chạy thật |
|---|---|---|
| `[]` | `compress=[]`; `summary="Chưa có giao dịch"` | Khớp |
| `["ok ", " OK", "Ok"]` | `[("OK", 3)]` | Khớp |
| `["OK", "FAIL", "OK"]` | `[("OK", 1), ("FAIL", 1), ("OK", 1)]` | Khớp |
| `["OK", "FAIL", "fail", "FAIL ", "OK"]` | `"OK x1, FAIL x3, OK x1 \| Cảnh báo: 3 lần thất bại liên tiếp"` | Khớp |
| `["FAIL", "OK", "FAIL", "FAIL"]` | Chuỗi `FAIL` dài nhất `2`, không có cảnh báo | Khớp |
| `["OK"] * 300 + ["FAIL"] * 4 + ["OK"] * 200` | Ba nhóm: `300 OK`, `4 FAIL`, `200 OK` | Khớp |

## 7. Độ phức tạp của `compress`

Gọi `n` là số trạng thái.

- Mỗi tầng dùng `statuses[1:]`, tạo list con dài `n - 1`, `n - 2`, ..., `0`. Tổng chi phí cắt là `O(n²)` thời gian.
- Khi ghép trạng thái trùng, `rest.copy()` sao chép phần kết quả còn lại. Khi ghép trạng thái khác, `[(status, 1)] + rest` cũng tạo và sao chép list. Tổng chi phí ghép là `O(n²)` trong trường hợp xấu nhất.
- Do đó thời gian của cách cài đặt dùng cắt và nối list là `O(n²)`.
- Bộ nhớ phụ: các slice và list kết quả còn tồn tại ở từng tầng; do đó bộ nhớ aux cũng có thể đạt `O(n²)` trong trường hợp cắt sâu và duy trì các kết quả cùng lúc.
- Ngoài ra, ngăn xếp đệ quy dùng `O(n)` mức lời gọi.
