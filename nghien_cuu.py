"""Nghiên cứu mở rộng: Đo thời gian chạy đáng tin cậy trong Python.

So sánh hai cách đo report_fast trên sổ 50.000 đơn (top = 3):
1. 20 lần đo riêng lẻ bằng time.perf_counter() -> in nhỏ nhất, lớn nhất, trung vị.
2. timeit.repeat(repeat=5, number=10) -> quy đổi về thời gian mỗi lần chạy (ms) và in nhỏ nhất, lớn nhất, trung vị.
"""
import statistics
import time
import timeit

from bao_cao_ca import make_big_orders, report_fast

ORDER_COUNT = 50000
TOP_RECENT = 3
PERF_RUNS = 20
REPEAT_COUNT = 5
NUMBER_PER_REPEAT = 10


def measure_perf_counter(orders, runs):
    """Đo thời gian thực thi từng lần riêng lẻ bằng time.perf_counter() (đơn vị ms)."""
    samples_ms = []
    for _ in range(runs):
        start_time = time.perf_counter()
        report_fast(orders, TOP_RECENT)
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        samples_ms.append(elapsed_ms)
    return samples_ms


def measure_timeit_repeat(orders, repeat, number):
    """Đo bằng timeit.repeat và quy đổi về thời gian trung bình cho 1 lần gọi (đơn vị ms)."""
    raw_totals_sec = timeit.repeat(
        lambda: report_fast(orders, TOP_RECENT),
        repeat=repeat,
        number=number,
    )
    return [(total_sec / number) * 1000 for total_sec in raw_totals_sec]


def summarize(label, samples_ms):
    """In bảng tóm tắt nhỏ nhất, lớn nhất và trung vị (ms)."""
    min_ms = min(samples_ms)
    max_ms = max(samples_ms)
    median_ms = statistics.median(samples_ms)
    print(f"--- {label} ---")
    print("Các lần đo (ms):", ", ".join(f"{value:.3f}" for value in samples_ms))
    print(f"Nhỏ nhất : {min_ms:.3f} ms")
    print(f"Lớn nhất : {max_ms:.3f} ms")
    print(f"Trung vị : {median_ms:.3f} ms")
    print()


def main():
    """Chạy thí nghiệm đo hiệu năng report_fast trên 50.000 đơn."""
    orders = make_big_orders(ORDER_COUNT)
    print(f"Thí nghiệm đo report_fast trên {ORDER_COUNT:,} đơn (top = {TOP_RECENT}):\n")

    perf_samples = measure_perf_counter(orders, PERF_RUNS)
    summarize(f"{PERF_RUNS} lần time.perf_counter riêng lẻ", perf_samples)

    repeat_samples = measure_timeit_repeat(orders, REPEAT_COUNT, NUMBER_PER_REPEAT)
    summarize(
        f"timeit.repeat(repeat={REPEAT_COUNT}, number={NUMBER_PER_REPEAT}) [ms/lần]",
        repeat_samples,
    )


if __name__ == "__main__":
    main()
