"""Chương trình menu dòng lệnh sổ đơn The Coffee House. Chạy: python main.py"""
from bao_cao_ca import DRINKS, make_orders, report_fast, add_order, find_order, benchmark

SIZES = (5000, 10000, 20000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== THE COFFEE HOUSE HỒ CON RÙA - SỔ ĐƠN =====")
    print("1. Ghi đơn mới")
    print("2. Báo cáo cuối ca")
    print("3. Tra cứu đơn")
    print("4. Đo so sánh bản cũ và bản mới")
    print("5. Thoát")


def add_menu(orders):
    """Chức năng 1: in thực đơn đánh số, hỏi số thứ tự món và số ly; in đơn mới hoặc "Lỗi: <thông báo>"."""
    for index, drink_name in enumerate(DRINKS, start=1):
        print(f"{index}. {drink_name}")
    drink_text = input("Chọn món: ")
    cups_text = input("Số ly: ")
    try:
        new_order = add_order(orders, drink_text, cups_text)
        print(f"Đã ghi {new_order[0]}: {new_order[2]} ly {new_order[1]}.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def report_menu(orders):
    """Chức năng 2: báo cáo bằng report_fast với top = 3."""
    if not orders:
        print("Ca này chưa có đơn nào.")
        return
    total_cups, drink_count, best_drink, best_cups, recent_codes = report_fast(orders, 3)
    print(f"Tổng: {total_cups} ly, {drink_count} món.")
    print(f"Bán chạy nhất: {best_drink} ({best_cups} ly).")
    print(f"3 đơn gần nhất: {', '.join(recent_codes)}")


def search_menu(orders):
    """Chức năng 3: tra cứu đơn theo mã (không phân biệt hoa thường)."""
    code_text = input("Mã đơn: ")
    order = find_order(orders, code_text)
    if order is None:
        print("Không tìm thấy đơn.")
    else:
        print(f"{order[0]}: {order[2]} ly {order[1]}.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian bản cũ và bản mới với n = 5.000, 10.000, 20.000."""
    rows = benchmark(SIZES)
    print("n | bản cũ (ms) | bản mới (ms)")
    prev_slow = None
    prev_fast = None

    for size, slow_ms, fast_ms in rows:
        if prev_slow is None:
            print(f"{size} | {slow_ms:.1f} | {fast_ms:.1f}")
        else:
            ratio_slow = slow_ms / prev_slow if prev_slow > 0 else 0.0
            ratio_fast = fast_ms / prev_fast if prev_fast > 0 else 0.0
            print(f"{size} | {slow_ms:.1f} (x{ratio_slow:.1f}) | {fast_ms:.1f} (x{ratio_fast:.1f})")
        prev_slow = slow_ms
        prev_fast = fast_ms


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    orders = make_orders()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nĐã chốt ca. Hẹn gặp lại!")
            break

        if choice == "1":
            add_menu(orders)
        elif choice == "2":
            report_menu(orders)
        elif choice == "3":
            search_menu(orders)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã chốt ca. Hẹn gặp lại!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
