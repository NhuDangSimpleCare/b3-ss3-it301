"""Nghiên cứu mở rộng: so sánh cách đo thời gian bằng perf_counter và timeit.repeat.
Chạy: python nghien_cuu.py
"""
import statistics
import time
import timeit
from bao_cao_ca import make_big_orders, report_fast


def main():
    n = 50000
    orders = make_big_orders(n)

    # Cách 1: 20 lần đo riêng lẻ bằng time.perf_counter()
    samples_pc = []
    for _ in range(20):
        t0 = time.perf_counter()
        report_fast(orders, 3)
        t1 = time.perf_counter()
        samples_pc.append((t1 - t0) * 1000)

    # Cách 2: timeit.repeat(repeat=5, number=10), đổi ra ms cho mỗi lần gọi
    raw_repeat = timeit.repeat(lambda: report_fast(orders, 3), repeat=5, number=10)
    samples_ti = [t * 1000 / 10 for t in raw_repeat]

    print(f"Đo report_fast trên {n:,} đơn (đơn vị: ms):")
    print(
        f"20 lần perf_counter | min: {min(samples_pc):.2f} | "
        f"max: {max(samples_pc):.2f} | median: {statistics.median(samples_pc):.2f}"
    )
    print(
        f"timeit.repeat(5,10) | min: {min(samples_ti):.2f} | "
        f"max: {max(samples_ti):.2f} | median: {statistics.median(samples_ti):.2f}"
    )


if __name__ == "__main__":
    main()
