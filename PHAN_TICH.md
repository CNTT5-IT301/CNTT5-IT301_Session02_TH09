# Phân tích và thiết kế: báo cáo cuối ca The Coffee House

## 1. Input / Output và Luồng chương trình

Mỗi đơn hàng trong sổ `orders` là một list `[mã_đơn, tên_món, số_ly]`, lưu theo thứ tự thời gian (cũ trước, mới sau). Thực đơn cố định `DRINKS` gồm 5 món (đánh số `1..5`).

### 1.1. Bảng Input / Output theo từng chức năng và các bẫy

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo & xử lý trong các bẫy |
|---|---|---|---|
| **1. Ghi đơn mới** (`add_menu`, `add_order`, `next_code`) | Số thứ tự món (`str`, hợp lệ là số nguyên `1..5`) và số ly (`str`, hợp lệ là số nguyên `1..20`) | Tự sinh mã tiếp theo `TCHxxxx` (`len(orders) + 1`), thêm `[mã, tên_món, số_ly]` vào cuối sổ và in: `Đã ghi <mã>: <số_ly> ly <tên_món>.` | **Bẫy 5:** Món ngoài `1..5` hoặc không phải số → `Lỗi: Món phải là số từ 1 đến 5`; số ly ngoài `1..20` hoặc không phải số nguyên → `Lỗi: Số ly phải là số nguyên từ 1 đến 20`. Sổ giữ nguyên, chương trình không dừng. |
| **2. Báo cáo cuối ca** (`report_menu`, `report_fast`) | Sổ `orders` (`list`) với `top = 3` (tổng quát mọi `top >= 0`) | Gồm 3 dòng:<br>`Tổng: <a> ly, <b> món.`<br>`Bán chạy nhất: <món> (<k> ly).`<br>`3 đơn gần nhất: <mã_1>, <mã_2>, ...` (mới nhất trước) | **Bẫy 1:** Món bằng số ly lấy món xuất hiện trước trong sổ (khớp `report_slow`).<br>**Bẫy 2:** Sổ rỗng → hàm trả về `(0, 0, None, 0, [])`, CLI in `Ca này chưa có đơn nào.`; `top = 0` trả `recent = []`; `top > len(orders)` lấy toàn bộ đơn theo thứ tự mới nhất trước.<br>**Bẫy 3 & 4:** Không đổi `orders`, xử lý `200.000` đơn trong dưới `2` giây. |
| **3. Tra cứu đơn** (`search_menu`, `find_order`) | Mã đơn (`str`, không phân biệt chữ hoa/thường, bỏ khoảng trắng đầu cuối) | Tìm thấy đơn → in `<mã>: <số_ly> ly <tên_món>.` | Không tìm thấy mã đơn trong sổ → in `Không tìm thấy đơn.` |
| **4. Đo so sánh bản cũ và bản mới** (`benchmark_menu`, `benchmark`) | Chọn `4` (đo cố định `n = 5.000, 10.000, 20.000`, `top = 3`) | In bảng tiêu đề `n \| bản cũ (ms) \| bản mới (ms)` và 3 dòng số đo kèm hệ số tăng `(x...)` so với kích thước liền trước. | **Bẫy 4:** Chỉ đo bản cũ tối đa ở `20.000` đơn (không chạy bản cũ ở `200.000` đơn vì quá chậm). |
| **5. Thoát & Menu chính** (`main`) | Lựa chọn menu chính (`str`, hợp lệ `"1"` đến `"5"`) | Chọn `5` → in `Đã chốt ca. Hẹn gặp lại!` và kết thúc vòng lặp. | **Bẫy 5:** Nhập ngoài `1..5` (vd `x`, `0`, `6`, `""`) → in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại. |

### 1.2. Luồng chương trình tổng thể (Mã giả)

```text
CHƯƠNG TRÌNH CHÍNH main():
    orders <- make_orders()      // Khởi tạo bản sao 6 đơn mẫu

    LẶP VÔ HẠN:
        In menu chính (1..5)
        Đọc choice từ người dùng (bắt EOFError/KeyboardInterrupt để thoát an toàn)

        NẾU choice == "1":
            In thực đơn DRINKS đánh số từ 1 đến 5
            Đọc drink_text và cups_text
            THỬ:
                new_order <- add_order(orders, drink_text, cups_text)
                In "Đã ghi <mã>: <số_ly> ly <tên_món>."
            BẮT ValueError AS err:
                In "Lỗi: " + err

        NGƯỢC LẠI NẾU choice == "2":
            NẾU orders rỗng:
                In "Ca này chưa có đơn nào."
            NGƯỢC LẠI:
                total, drink_count, best_drink, best_cups, recent <- report_fast(orders, 3)
                In "Tổng: <total> ly, <drink_count> món."
                In "Bán chạy nhất: <best_drink> (<best_cups> ly)."
                In "3 đơn gần nhất: " + nối(recent, ", ")

        NGƯỢC LẠI NẾU choice == "3":
            Đọc code_text
            order <- find_order(orders, code_text)
            NẾU order là None -> in "Không tìm thấy đơn."
            NGƯỢC LẠI -> in "<mã>: <số_ly> ly <tên_món>."

        NGƯỢC LẠI NẾU choice == "4":
            rows <- benchmark((5000, 10000, 20000))
            In tiêu đề bảng và từng dòng kết quả kèm tỉ lệ tăng so với kích thước trước

        NGƯỢC LẠI NẾU choice == "5":
            In "Đã chốt ca. Hẹn gặp lại!"
            THOÁT vòng lặp

        NGƯỢC LẠI:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 2. Các đoạn của `report_slow`

Gọi $n$ là số đơn trong sổ (`len(orders)`), $d$ là số món khác nhau xuất hiện trong sổ ($d \le n$; trong dữ liệu giả lập `make_big_orders`, $d = 30$), và $k = \text{top}$.

| Đoạn | Việc làm | Thao tác list | Số bước theo $n, d$ | Big-O |
|---|---|---|---|---|
| **Đoạn 1** (dòng 27–30) | Gom danh sách các món khác nhau `drinks` theo thứ tự xuất hiện đầu tiên | `order[1] not in drinks` (dò tuyến tính $O(d)$ trên mỗi đơn) và `drinks = drinks + [order[1]]` (tạo list mới, sao chép lại toàn bộ `drinks` mỗi lần gặp món mới) | Tối đa $n \cdot d$ phép so sánh + $\frac{d(d+1)}{2}$ phép sao chép khi nối `+` | $O(n \cdot d + d^2)$ |
| **Đoạn 2** (dòng 31–38) | Với mỗi món trong `drinks`, duyệt toàn bộ `orders` để cộng tổng số ly rồi chọn món lớn nhất (`>`) | Vòng lặp lồng `for drink in drinks:` → `for order in orders:` | $d \cdot n$ lần lặp kiểm tra `order[1] == drink` | $O(n \cdot d)$ |
| **Đoạn 3** (dòng 39–41) | Tính tổng số ly bán ra trong ca `total` | Duyệt tuần tự `orders` một lượt | $n$ phép cộng | $O(n)$ |
| **Đoạn 4a** (dòng 42–44) | Xây danh sách toàn bộ mã đơn theo thứ tự mới nhất trước | `recent.insert(0, order[0])` trong vòng lặp $n$ lần — mỗi lần chèn đầu list phải dịch phải toàn bộ phần tử hiện có | $0 + 1 + 2 + \dots + (n - 1) = \frac{n(n - 1)}{2}$ phép dịch chuyển phần tử | **$O(n^2)$** |
| **Đoạn 4b** (dòng 45–46) | Cắt bớt `recent` để chỉ giữ `top` phần tử đầu | `recent.pop()` ở cuối list ($O(1)$ mỗi lần) lặp $\max(0, n - k)$ lần | $\max(0, n - k)$ bước | $O(n)$ |

### Đoạn nào làm bản cũ chậm nhất khi $n$ lớn?

**Đoạn 4a (`recent.insert(0, order[0])`) là đoạn làm `report_slow` chậm nhất khi $n$ lớn.**
- Trong Python, `list` được cài đặt bằng mảng động liên tiếp trong bộ nhớ. Mỗi lệnh `insert(0, x)` phải dời toàn bộ $i$ phần tử đang có sang phải 1 ô trước khi ghi `x` vào vị trí `0`.
- Lặp thao tác này cho toàn bộ $n$ đơn tạo ra $\frac{n(n-1)}{2}$ lần dịch chuyển — độ phức tạp **$O(n^2)$**, trong khi các đoạn khác chỉ tuyến tính theo $n$ ($O(n)$ hoặc $O(n \cdot d)$ khi $d$ nhỏ/cố định).
- Ví dụ với $n = 200.000$ đơn: chỉ riêng vòng lặp `insert(0, ...)` phải dịch chuyển gần **20 tỷ phần tử**, khiến chương trình chạy mất nhiều giây đến hàng chục giây dù cuối cùng lại bỏ đi tới $199.997$ phần tử ở bước `pop()`.

---

## 3. Thiết kế `report_fast`

Để tuân thủ đầy đủ ràng buộc (không dùng `dict`, `set`, `insert(0, ...)`, `pop(0)`, nối list bằng `+` trong vòng lặp; không gọi `report_slow`; không sửa `orders`) nhưng vẫn giữ kết quả khớp tuyệt đối với `report_slow`:

### 3.1. Đối chiếu thay thế từng đoạn

| Đoạn ở `report_slow` | Vấn đề | Cách thay thế trong `report_fast` | Lợi ích |
|---|---|---|---|
| **Đoạn 1 + 2 + 3** (3 vòng lặp riêng lẻ, có `+ [x]` và lồng `d × n`) | Duyệt `orders` tới $d + 2$ lần; tạo list trung gian liên tục bằng `+` | **Gộp vào 1 vòng lặp duy nhất** duyệt `orders` với 2 list song song: `drink_names` (lưu tên món theo thứ tự xuất hiện đầu tiên) và `drink_cups` (lưu tổng số ly tương ứng). Mỗi đơn cộng ngay vào `total`; dùng `drink_names.index(drink_name)` (chạy mức C) để cập nhật `drink_cups[idx] += cups`, nếu chưa có (`ValueError`) thì `.append()` ($O(1)$ khấu hao) vào cả 2 list. | Chỉ duyệt `orders` đúng **1 lượt**, bỏ hoàn toàn phép nối `+` trong vòng lặp, giảm đáng kể hằng số thực thi. |
| **Tìm món bán chạy nhất** (trong Đoạn 2) | Phải lặp lại `orders` $d$ lần | Sau vòng lặp trên, chỉ cần duyệt 2 list song song độ dài $d$: `if drink_cups[index] > best_cups:` cập nhật `best_drink, best_cups`. Vì `drink_names` giữ đúng thứ tự xuất hiện đầu tiên và dùng so sánh nghiêm ngặt `>`, khi bằng số ly luôn lấy món xuất hiện trước (**Bẫy 1**). | Giảm từ $O(n \cdot d)$ xuống **$O(d)$**. |
| **Đoạn 4a + 4b** (`insert(0, ...)` $O(n^2)$ + `pop()` $O(n)$) | Chèn đầu list $n$ lần rồi lại xóa $n - \text{top}$ phần tử | Không đảo cả danh sách; chỉ lấy trực tiếp tối đa `recent_limit = min(top, len(orders))` phần tử ở cuối `orders` bằng vòng lặp chỉ số lùi: `range(n - 1, n - 1 - recent_limit, -1)`. | Giảm từ **$O(n^2)$** xuống **$O(\min(n, \text{top}))$** (với `top = 3` chỉ tốn đúng **3 bước — $O(1)$**), không sửa `orders`, xử lý chuẩn `top = 0`, `top > n`, sổ rỗng (**Bẫy 2**). |

### 3.2. Mã giả của `report_fast`

```text
HÀM report_fast(orders, top):
    drink_names <- []
    drink_cups <- []
    total <- 0

    // Duyệt orders đúng 1 lượt: tính tổng ly và cộng dồn từng món
    VỚI MỖI order TRONG orders:
        total <- total + order[2]
        NẾU order[1] có trong drink_names tại vị trí idx:
            drink_cups[idx] <- drink_cups[idx] + order[2]
        NGƯỢC LẠI:
            drink_names.append(order[1])
            drink_cups.append(order[2])

    // Chọn món bán chạy nhất (bằng nhau giữ món xuất hiện trước)
    best_drink <- None
    best_cups <- 0
    VỚI i TỪ 0 ĐẾN độ_dài(drink_names) - 1:
        NẾU drink_cups[i] > best_cups:
            best_drink <- drink_names[i]
            best_cups <- drink_cups[i]

    // Lấy tối đa top đơn gần nhất từ cuối sổ theo thứ tự mới nhất trước
    n <- độ_dài(orders)
    limit <- min(top, n)
    recent <- [orders[i][0] với i đi từ n - 1 lùi về n - limit]

    TRẢ VỀ (total, độ_dài(drink_names), best_drink, best_cups, recent)
```

---

## 4. Big-O và số đo

| Bản | Big-O thời gian | Bộ nhớ phụ |
|---|---|---|
| `report_slow` | $O(n^2 + n \cdot d + d^2) = O(n^2)$ (do $d \le n$ và bước `insert(0)` tốn $O(n^2)$) | $O(n + d) = O(n)$ (list `recent` phình tới $n$ phần tử trước khi `pop()`) |
| `report_fast` | $O(n \cdot d + \min(n, \text{top}))$ (với thực đơn $d$ cố định và `top = 3` thì là **$O(n)$**) | $O(d + \min(n, \text{top}))$ (với $d$ cố định và `top = 3` thì là **$O(1)$**) |

**Phiên bản Python, máy đo:** Python `3.9.6`, macOS (`macOS-27.2.1-arm64`, Apple Silicon `arm64`).

Kết quả chạy chức năng 4 (`benchmark((5000, 10000, 20000))`, `top = 3`, `d = 30`):

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 5.000 | 9.8 | 1.3 |
| 10.000 | 26.5 (x2.7) | 2.5 (x1.9) |
| 20.000 | 89.5 (x3.4) | 5.1 (x2.1) |

- **Đo bổ sung `report_fast` với $n = 200.000$ đơn:** **`50.4 ms`** ($\approx 0{,}050$ giây), nhanh hơn ngưỡng yêu cầu `2 giây` gần **40 lần**.
- **Giải thích xu hướng tỉ lệ tăng:**
  - Ở `report_fast`, mỗi khi $n$ tăng gấp đôi ($5.000 \to 10.000 \to 20.000$), thời gian tăng đúng **$\approx 2\times$** (`x1.9`, `x2.1`), khớp chính xác với độ phức tạp tuyến tính $O(n)$ (với $d = 30$ cố định).
  - Ở `report_slow`, tỉ lệ tăng nhảy từ **`x2.7`** ($5.000 \to 10.000$) lên **`x3.4`** ($10.000 \to 20.000$) và tiến dần về **`x4.0`** khi $n$ lớn hơn nữa, vì thành phần bậc hai $O(n^2)$ từ `insert(0, ...)` ngày càng lấn át hoàn toàn các thành phần tuyến tính $O(n \cdot d)$.

---

## Nghiên cứu mở rộng

### Cách đo thời gian đáng tin trong Python

1. **`time.perf_counter()`:** Trả về giá trị của bộ đếm hiệu năng độ phân giải cao nhất của hệ thống, đơn điệu tăng (không bị ảnh hưởng nếu đồng hồ hệ thống bị chỉnh lại giờ như `time.time()`). Tuy nhiên, nếu chỉ đo **1 lần đơn lẻ**, kết quả dễ bị nhiễu bởi tải tức thời của hệ điều hành hoặc Garbage Collector (GC) của Python.
2. **`timeit.repeat(stmt, repeat=5, number=10)`:**
   - Tự động dùng `time.perf_counter()` làm đồng hồ mặc định.
   - **Tạm tắt bộ thu gom rác (GC)** trong lúc đo để tránh các xung trễ bất ngờ từ GC làm lệch kết quả thuật toán.
   - Chạy `number` lần liên tiếp trong mỗi lượt (`number = 10`) để giảm sai số độ phân giải đồng hồ và chi phí gọi hàm, sau đó lặp lại `repeat = 5` lần để thu được một tập mẫu gồm 5 kết quả độc lập.
3. **Vì sao lấy giá trị nhỏ nhất (`min`) hoặc trung vị (`median`) thay vì một lần đo hay trung bình (`mean`)?**
   - Tài liệu chính thức của Python khuyến nghị lấy **`min`** (giá trị nhỏ nhất) cho micro-benchmark: nhiễu từ hệ điều hành, tiến trình nền chỉ có thể làm chương trình chạy **chậm đi** (cộng thêm thời gian chờ), không bao giờ làm CPU chạy nhanh hơn tốc độ thực của thuật toán; vì vậy giá trị nhỏ nhất phản ánh sát nhất chi phí thực sự của đoạn code.
   - Trong thực tế, **trung vị (`median`)** cũng rất hữu ích để đánh giá hiệu năng điển hình mà vẫn **kháng nhiễu ngoại lai (outliers)** — khác với trung bình cộng (`mean`) dễ bị kéo lệch mạnh chỉ vì 1–2 lần đo bị hệ điều hành ngắt quãng.

### Số liệu thực nghiệm từ `nghien_cuu.py` (`report_fast` trên 50.000 đơn, `top = 3`)

| Cách đo | Nhỏ nhất | Lớn nhất | Trung vị |
|---|---|---|---|
| 20 lần `perf_counter` riêng lẻ | 12.368 ms | 13.384 ms | 12.533 ms |
| `timeit.repeat(repeat=5, number=10)` (ms/lần) | 12.455 ms | 12.611 ms | 12.546 ms |

### Giải thích vì sao các lần đo chênh nhau

- **Biên độ dao động:** 20 lần đo `perf_counter` riêng lẻ có độ chênh giữa lớn nhất và nhỏ nhất lên tới **`1.016 ms`** (~8,2%, ví dụ lần đầu tiên `13.208 ms` và một lần vọt lên `13.384 ms`), trong khi `timeit.repeat(repeat=5, number=10)` chỉ dao động **`0.156 ms`** (~1,2%).
- **Nguyên nhân chênh lệch giữa các lần đo:**
  1. **Hiệu ứng làm nóng bộ nhớ đệm (CPU cache warm-up):** Ở lần chạy đầu tiên (`13.208 ms`), dữ liệu danh sách `orders` và bytecode chưa nằm trọn trong bộ nhớ đệm L1/L2 của CPU nên chậm hơn các lần ngay sau đó (`12.422 ms`).
  2. **Bộ lập lịch của hệ điều hành (OS Scheduler & Context Switching):** Máy tính luôn chạy nhiều tiến trình nền song song; khi hệ điều hành tạm ngắt tiến trình Python để cấp CPU cho tác vụ khác, thời gian tường (`perf_counter`) vẫn tiếp tục chạy nên sinh ra các điểm nhảy vọt (như `13.384 ms`).
  3. **Garbage Collector (GC) và cấp phát bộ nhớ của Python:** Khi đo bằng `perf_counter`, GC vẫn bật nên có thể kích hoạt giữa chừng. `timeit` tạm tắt GC trong lúc đo và lấy trung bình mỗi cụm `number = 10` lần chạy nên kết quả ổn định hơn rõ rệt.
  4. **Thay đổi xung nhịp CPU (Dynamic Frequency Scaling / Turbo Boost):** CPU hiện đại tự điều chỉnh xung nhịp theo tải và nhiệt độ, tạo ra dao động nhỏ vài phần trăm giữa các đợt chạy.

### Nguồn đã đọc

1. Python Software Foundation, *`timeit` — Measure execution time of small code snippets* (mục `Timer.repeat` và lưu ý chọn `min()`): https://docs.python.org/3/library/timeit.html
2. Python Software Foundation, *`time` — Time access and conversions* (mục `time.perf_counter()`): https://docs.python.org/3/library/time.html#time.perf_counter
3. Python Wiki, *TimeComplexity* (độ phức tạp các thao tác trên `list` như `insert(0)`, `append()`, `pop()`, `in`): https://wiki.python.org/moin/TimeComplexity
4. Hỗ trợ giải thích tổng hợp bởi AI (Antigravity / Gemini), đã đối chiếu lại với tài liệu chính thức của Python và kiểm chứng bằng thực nghiệm trực tiếp qua `nghien_cuu.py`.
