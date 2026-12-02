# Phân tích và thiết kế: báo cáo cuối ca The Coffee House

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Ghi đơn mới | `drink_text` (str -> int 1..5), `cups_text` (str -> int 1..20) | In thực đơn 1..5, sau đó `Đã ghi <MÃ>: <số ly> ly <tên món>.` | Món ngoài 1..5 hoặc không phải số: `Lỗi: Món phải là số từ 1 đến 5`<br>Số ly ngoài 1..20 hoặc không phải số nguyên: `Lỗi: Số ly phải là số nguyên từ 1 đến 20` |
| 2. Báo cáo cuối ca | Không có (chọn `2`) | `Tổng: <a> ly, <b> món.`<br>`Bán chạy nhất: <món> (<k> ly).`<br>`3 đơn gần nhất: <mã>, ...` | Sổ rỗng: `Ca này chưa có đơn nào.`<br>Bằng số ly: lấy món xuất hiện trước trong sổ.<br>`top = 0` hoặc `top > len(orders)`: trả về rỗng hoặc tối đa `len(orders)` mã. |
| 3. Tra cứu đơn | `code` (str, không phân biệt hoa thường) | `<MÃ>: <số ly> ly <tên món>.` | Không có mã trong sổ: `Không tìm thấy đơn.` |
| 4. Đo so sánh bản cũ và bản mới | Không có (chọn `4`) | Bảng thời gian (ms) và tỉ lệ tăng với `n = 5000, 10000, 20000` | Không có bẫy nhập liệu. |
| 5. Thoát | Chọn `5` | `Đã chốt ca. Hẹn gặp lại!` và kết thúc | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Các đoạn của report_slow

Gọi $n$ là số đơn hàng (`len(orders)`), $d$ là số món khác nhau (`len(drinks)`), $t = \text{top}$.

| Đoạn | Việc làm | Thao tác list | Số bước theo n, d | Big-O |
|---|---|---|---|---|
| 1 (dòng 27-30) | Thu thập danh sách các món khác nhau `drinks` | `order[1] not in drinks` ($O(d)$) và `drinks = drinks + [order[1]]` (tạo list mới, sao chép toàn bộ $O(d)$) | $n \cdot d + \frac{d(d+1)}{2}$ | $O(n \cdot d + d^2)$ |
| 2 (dòng 31-38) | Tính tổng số ly từng món và tìm món bán chạy nhất | Lồng 2 vòng lặp: với mỗi món trong `drinks`, duyệt lại toàn bộ `orders` | $d \cdot n$ | $O(n \cdot d)$ |
| 3 (dòng 39-41) | Tính tổng số ly của cả ca | Duyệt tuyến tính `orders` | $n$ | $O(n)$ |
| 4 (dòng 42-46) | Lấy `top` mã đơn gần nhất (mới nhất trước) | `recent.insert(0, order[0])` dịch chuyển toàn bộ phần tử sang phải ở mỗi bước; sau đó `recent.pop()` cắt đuôi | $\frac{n(n-1)}{2} + \max(0, n - t)$ | $O(n^2)$ |

**Đoạn làm bản cũ chậm nhất khi $n$ lớn:** Đoạn 4 (`recent.insert(0, order[0])`) vì mỗi lần chèn vào đầu list phải dịch chuyển toàn bộ phần tử hiện có sang phải, tốn $O(n^2)$. Với $n = 200.000$, riêng đoạn này thực hiện khoảng $2 \times 10^{10}$ phép dịch chuyển phần tử.

## 3. Thiết kế report_fast

Tuân thủ ràng buộc không dùng `dict`, `set`, `insert(0, ...)`, `pop(0)`, hay nối list bằng `+` trong vòng lặp:

- **Thay Đoạn 1 + 2 + 3 bằng 1 lượt duyệt duy nhất:**
  - Dùng hai list song song `drinks = []` và `cups_by_drink = []`.
  - Duyệt từng `(code, drink_name, cups)` trong `orders`: cộng dồn `total += cups`; tìm vị trí `drink_name` bằng `drinks.index(drink_name)` (chạy ở tầng C). Nếu có thì cộng `cups_by_drink[idx] += cups`, nếu chưa (`ValueError`) thì `append` vào cuối cả hai list ($O(1)$ amortized).
  - Sau vòng lặp, duyệt `drinks` đúng 1 lần ($O(d)$) tìm `best` với điều kiện `>` nghiêm ngặt nên các món bằng số ly tự động giữ món xuất hiện trước.
- **Thay Đoạn 4 bằng truy cập ngược từ cuối sổ:**
  - Nếu `top <= 0`: `recent = []`.
  - Ngược lại duyệt chỉ số từ `len(orders) - 1` lùi về `max(-1, len(orders) - 1 - top)` với bước `-1` để lấy trực tiếp mã đơn. Chỉ tốn $O(\min(n, \text{top}))$ thay vì $O(n^2)$ và không làm thay đổi `orders`.

## 4. Big-O và số đo

| Bản | Big-O thời gian | Bộ nhớ phụ |
|---|---|---|
| `report_slow` | $O(n^2 + n \cdot d)$ (khi $d$ cố định là $O(n^2)$) | $O(n + d)$ (list `recent` phình tới $n$ phần tử trước khi cắt) |
| `report_fast` | $O(n \cdot d + \min(n, \text{top}))$ (khi số món $d$ cố định là $O(n)$) | $O(d + \min(n, \text{top}))$ |

Phiên bản Python, máy đo: Python 3.14.6 trên Windows.

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 5.000 | 6.4 | 0.9 |
| 10.000 | 18.4 (x2.9) | 1.9 (x2.0) |
| 20.000 | 52.4 (x2.8) | 3.6 (x2.0) |

## Nghiên cứu mở rộng

Cách đo thời gian đáng tin:
- **`time.perf_counter()`** dùng bộ đếm hiệu năng cao, đơn điệu (monotonic, không bị nhảy lùi khi đồng hồ hệ thống đổi) với độ phân giải cao nhất sẵn có trên máy, phù hợp đo khoảng thời gian ngắn.
- **`timeit.repeat(stmt, repeat=5, number=10)`** tạm tắt bộ thu gom rác (garbage collector) trong lúc đo và chạy lặp nhiều lần liên tiếp (`number=10`) trong mỗi đợt (`repeat=5`) để giảm nhiễu do chi phí gọi hàm đo và dao động hệ thống.
- **Vì sao lấy giá trị nhỏ nhất (min) hoặc trung vị (median) thay vì 1 lần đo:** Hệ điều hành đa nhiệm có thể ngắt tiến trình giữa chừng để phục vụ tiến trình nền, đổi xung nhịp CPU (Turbo Boost / tiết kiệm điện), hoặc phát sinh cache miss / GC. Các yếu tố nhiễu này chỉ có thể làm thời gian đo **chậm thêm** chứ không thể làm code chạy nhanh hơn khả năng thật; vì vậy `min` phản ánh sát nhất tốc độ thực của thuật toán khi ít nhiễu nhất, còn `median` phản ánh thời gian điển hình mà không bị kéo lệch bởi các lần đo bất thường (outliers).

| Cách đo | Nhỏ nhất | Lớn nhất | Trung vị |
|---|---|---|---|
| 20 lần `perf_counter` | 8.89 ms | 17.58 ms | 11.16 ms |
| `timeit.repeat(repeat=5, number=10)` | 9.25 ms | 11.24 ms | 9.48 ms |

Giải thích: Trong 20 lần đo lẻ bằng `perf_counter`, lần chậm nhất (`17.58 ms`) gần gấp đôi lần nhanh nhất (`8.89 ms`) do bị nhiễu bởi lập lịch tiến trình của Windows, trạng thái cache CPU và garbage collector. Khi dùng `timeit.repeat(repeat=5, number=10)`, thời gian mỗi đợt được trung bình trên 10 lần chạy liên tiếp và tắt GC nên biên độ dao động hẹp hơn hẳn (`9.25 ms` đến `11.24 ms`), giúp kết quả ổn định và đáng tin cậy hơn.

Nguồn đã đọc:

1. Python Documentation — `timeit` (Measure execution time of small code snippets): https://docs.python.org/3/library/timeit.html
2. Python Documentation — `time.perf_counter()`: https://docs.python.org/3/library/time.html#time.perf_counter
