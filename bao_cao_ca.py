"""Nghiệp vụ sổ đơn trong ca và báo cáo cuối ca của cửa hàng The Coffee House Hồ Con Rùa.

Mỗi đơn là một list: [mã đơn, tên món, số ly]. Sổ xếp theo thời gian, cũ trước mới sau.
"""
import timeit

DRINKS = ["Cà phê sữa đá", "Trà đào cam sả", "Bạc xỉu", "Trà sữa oolong", "Cold brew"]
SAMPLE_ORDERS = [
    ["TCH0001", "Bạc xỉu", 2], ["TCH0002", "Trà đào cam sả", 1], ["TCH0003", "Cà phê sữa đá", 3],
    ["TCH0004", "Bạc xỉu", 1], ["TCH0005", "Trà đào cam sả", 3], ["TCH0006", "Cold brew", 1],
]


def make_orders():
    """Có sẵn. Trả về bản sao sổ đơn mẫu."""
    return [o[:] for o in SAMPLE_ORDERS]


def make_big_orders(n):
    """Có sẵn. Sổ giả lập n đơn với 30 món khác nhau."""
    return [[f"TCH{k + 1:04d}", f"Món {(k * 7) % 30}", 1 + k % 4] for k in range(n)]


def report_slow(orders, top):
    """Có sẵn. Bản cũ đang chạy, KHÔNG sửa. Trả về bộ (tổng số ly, số món khác nhau, món bán nhiều ly nhất
    (bằng nhau lấy món xuất hiện trước trong sổ; sổ rỗng là None), số ly của món đó, list mã của top đơn gần nhất, mới nhất trước)."""
    drinks = []
    for order in orders:
        if order[1] not in drinks:
            drinks = drinks + [order[1]]
    best, best_cups = None, 0
    for drink in drinks:
        cups = 0
        for order in orders:
            if order[1] == drink:
                cups += order[2]
        if cups > best_cups:
            best, best_cups = drink, cups
    total = 0
    for order in orders:
        total += order[2]
    recent = []
    for order in orders:
        recent.insert(0, order[0])
    while len(recent) > top:
        recent.pop()
    return total, len(drinks), best, best_cups, recent


def report_fast(orders, top):
    """Cùng kết quả với report_slow cho mọi sổ và mọi top >= 0; 200.000 đơn trong 2 giây; không sửa orders.
    Không gọi report_slow; không dùng insert(0, ...), pop(0), nối list bằng + trong vòng lặp; không dùng dict, set."""
    # Dùng hai list song song lưu tên món (theo thứ tự xuất hiện đầu tiên) và tổng số ly từng món
    drink_names = []
    drink_cups = []
    total = 0

    # Gộp tính tổng số ly và cộng dồn số ly theo từng món trong một vòng lặp duy nhất
    for order in orders:
        drink_name = order[1]
        cups = order[2]
        total += cups
        try:
            drink_index = drink_names.index(drink_name)
            drink_cups[drink_index] += cups
        except ValueError:
            drink_names.append(drink_name)
            drink_cups.append(cups)

    # Tìm món bán nhiều ly nhất; dùng dấu > để khi bằng nhau vẫn giữ món xuất hiện trước
    best_drink = None
    best_cups = 0
    for index in range(len(drink_names)):
        if drink_cups[index] > best_cups:
            best_drink = drink_names[index]
            best_cups = drink_cups[index]

    # Lấy trực tiếp tối đa top đơn ở cuối sổ theo thứ tự mới nhất trước (duyệt ngược chỉ số cuối)
    order_count = len(orders)
    recent_limit = top if top < order_count else order_count
    recent_codes = [orders[index][0] for index in range(order_count - 1, order_count - 1 - recent_limit, -1)]

    return total, len(drink_names), best_drink, best_cups, recent_codes


def next_code(orders):
    """Mã đơn tiếp theo: "TCH" + số thứ tự 4 chữ số, số thứ tự = số đơn hiện có + 1."""
    return f"TCH{len(orders) + 1:04d}"


def add_order(orders, drink_text, cups_text):
    """Ghi đơn mới vào cuối sổ, trả về đơn. drink_text là số thứ tự món trong DRINKS (1-5).
    Lỗi (sổ giữ nguyên): "Món phải là số từ 1 đến 5", "Số ly phải là số nguyên từ 1 đến 20"."""
    # Kiểm tra số thứ tự món phải là số nguyên từ 1 đến 5
    raw_drink = drink_text.strip()
    if not (raw_drink.isascii() and raw_drink.isdigit()):
        raise ValueError("Món phải là số từ 1 đến 5")
    drink_number = int(raw_drink)
    if drink_number < 1 or drink_number > len(DRINKS):
        raise ValueError("Món phải là số từ 1 đến 5")

    # Kiểm tra số ly phải là số nguyên từ 1 đến 20
    raw_cups = cups_text.strip()
    if not (raw_cups.isascii() and raw_cups.isdigit()):
        raise ValueError("Số ly phải là số nguyên từ 1 đến 20")
    cups = int(raw_cups)
    if cups < 1 or cups > 20:
        raise ValueError("Số ly phải là số nguyên từ 1 đến 20")

    # Tạo đơn mới với mã tự tăng và ghi vào cuối sổ
    new_order = [next_code(orders), DRINKS[drink_number - 1], cups]
    orders.append(new_order)
    return new_order


def find_order(orders, code):
    """Đơn có mã code (không phân biệt hoa thường) hoặc None."""
    target_code = code.strip().upper()
    for order in orders:
        if order[0].upper() == target_code:
            return order
    return None


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_orders(n) và top = 3: đo bằng timeit một lần report_slow và report_fast (ms).
    Trả về list bộ (n, ms bản cũ, ms bản mới)."""
    results = []
    for size in sizes:
        sample_orders = make_big_orders(size)
        # Đo thời gian chạy của bản cũ và bản mới (đổi từ giây sang mili giây)
        slow_ms = timeit.timeit(lambda: report_slow(sample_orders, 3), number=number) * 1000 / number
        fast_ms = timeit.timeit(lambda: report_fast(sample_orders, 3), number=number) * 1000 / number
        results.append((size, slow_ms, fast_ms))
    return results
