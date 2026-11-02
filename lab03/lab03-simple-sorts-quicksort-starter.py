#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 3. Простые сортировки и QuickSort с рандомизацией — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-03 и правилами использования генеративного ИИ
(docs/ai-verification.md).

Запуск: python lab03-simple-sorts-quicksort-starter.py --variant N
"""
from __future__ import annotations
import argparse
import random
import statistics
import sys
import time
import traceback

# Простые сортировки со счётчиками

def bubble_sort(a: list) -> tuple[list, int, int]:
    arr = list(a)
    comparisons = 0
    swaps = 0
    n = len(arr)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            comparisons += 1
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True
        if not swapped:
            break
    return arr, comparisons, swaps


def insertion_sort(a: list) -> tuple[list, int, int]:
    arr = list(a)
    comparisons = 0
    moves = 0
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if arr[j] > key:
                arr[j + 1] = arr[j]
                moves += 1
                j -= 1
            else:
                break
        arr[j + 1] = key
        if j + 1 != i:
            moves += 1
    return arr, comparisons, moves


def selection_sort(a: list) -> tuple[list, int, int]:
    arr = list(a)
    comparisons = 0
    swaps = 0
    n = len(arr)
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            comparisons += 1
            if arr[j] < arr[min_idx]:
                min_idx = j
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
            swaps += 1
    return arr, comparisons, swaps


# QuickSort с рандомизированным опорным элементом

def quick_sort(a: list, rng: random.Random | None = None) -> list:
    arr = list(a)

    def _partition(lo: int, hi: int) -> int:
        # случайный pivot меняем с последним и разбиваем (схема Ломуто)
        p_idx = rng.randrange(lo, hi + 1)
        arr[p_idx], arr[hi] = arr[hi], arr[p_idx]
        pivot = arr[hi]
        i = lo - 1
        for j in range(lo, hi):
            if arr[j] <= pivot:
                i += 1
                if i != j:
                    arr[i], arr[j] = arr[j], arr[i]
        arr[i + 1], arr[hi] = arr[hi], arr[i + 1]
        return i + 1

    def _insertion_range(lo: int, hi: int) -> None:
        for i in range(lo + 1, hi + 1):
            key = arr[i]
            j = i - 1
            while j >= lo:
                if arr[j] > key:
                    arr[j + 1] = arr[j]
                    j -= 1
                else:
                    break
            arr[j + 1] = key

    stack = [(0, len(arr) - 1)]
    while stack:
        lo, hi = stack.pop()
        while lo < hi:
            if hi - lo < 16:
                _insertion_range(lo, hi)
                break
            p = _partition(lo, hi)
            if p - lo < hi - p:
                stack.append((p + 1, hi))
                hi = p - 1
            else:
                stack.append((lo, p - 1))
                lo = p + 1

    return arr


# Добавление счётчиков

def stability_demo() -> None:
    class _W:
        __slots__ = ("k", "tag")

        def __init__(self, k, tag):
            self.k, self.tag = k, tag

        def __lt__(self, o): return self.k < o.k
        def __gt__(self, o): return self.k > o.k
        def __le__(self, o): return self.k <= o.k
        def __eq__(self, o): return self.k == o.k

    def unwrap(lst):
        return [(w.k, w.tag) for w in lst]

    data = [(2, "a"), (1, "b"), (2, "c"), (1, "d"), (2, "e")]
    reference = sorted(data, key=lambda p: p[0])
    wrapped = [_W(k, t) for k, t in data]

    results = {
        "bubble_sort":    unwrap(bubble_sort(wrapped)[0]),
        "insertion_sort": unwrap(insertion_sort(wrapped)[0]),
        "selection_sort": unwrap(selection_sort(wrapped)[0]),
        "quick_sort":     unwrap(quick_sort(wrapped, random.Random(0))),
    }

    print(f"вход:      {data}")
    print(f"эталон:    {reference}  (sorted(), стабильна)")
    for name, res in results.items():
        verdict = "СТАБИЛЬНА" if res == reference else "НЕСТАБИЛЬНА"
        print(f"{name:<15}: {res}  -> {verdict}")

# Классы входов

def make_inputs(n: int, seed: int) -> dict[str, list[int]]:
    rng = random.Random(seed + n)  # свой поток для каждого размера
    data = [rng.randint(-1_000_000, 1_000_000) for _ in range(n)]
    return {
        "упорядоченный": sorted(data),
        "случайный": data,
        "обратный": sorted(data, reverse=True),
    }

# Верефикация

ALGORITHMS = {
    "bubble_sort": lambda a: bubble_sort(a)[0],
    "insertion_sort": lambda a: insertion_sort(a)[0],
    "selection_sort": lambda a: selection_sort(a)[0],
    "quick_sort": lambda a: quick_sort(a, random.Random(0)),
}


def is_sorted(a: list) -> bool:
    return all(a[i] <= a[i + 1] for i in range(len(a) - 1))

class SelfCheckError(Exception):
    pass

def expect(condition: bool, message: str) -> None:
    if not condition:
        raise SelfCheckError(message)


def check_algorithm(fn) -> None:
    boundary = [
        [],
        [7],
        [5, 5, 5, 5],
        [1, 2, 3, 4, 5],
        [5, 4, 3, 2, 1],
    ]
    for a in boundary:
        res = fn(list(a))
        expect(isinstance(res, list), f"на {a} возвращён {type(res).__name__}, а не список")
        expect(is_sorted(res), f"нарушен порядок на {a}: получено {res}")
        expect(sorted(res) == sorted(a), f"не перестановка входа {a}: получено {res}")

    # Сверка с эталоном из стандартной библиотеки на сотнях случайных входов.
    rng = random.Random(0)
    for _ in range(300):
        a = [rng.randint(-100, 100) for _ in range(rng.randint(0, 80))]
        res = fn(list(a))
        expect(res == sorted(a), f"расходится с sorted() на {a}: получено {res}")


def check_counters() -> None:
    _, comparisons, _ = selection_sort([3, 1, 2, 5, 4])
    expect(comparisons == 10,f"selection_sort: неверный счётчик сравнений — {comparisons}, ожидалось 10")

    _, cmp_b, swp_b = bubble_sort([1, 2, 3, 4, 5])
    expect(cmp_b == 4, f"bubble на упорядоченном: сравнений {cmp_b}, ожидалось 4")
    expect(swp_b == 0, f"bubble на упорядоченном: обменов {swp_b}, ожидалось 0")

    _, cmp_i, mv_i = insertion_sort([1, 2, 3, 4, 5])
    expect(cmp_i == 4, f"insertion на упорядоченном: сравнений {cmp_i}, ожидалось 4")
    expect(mv_i == 0, f"insertion на упорядоченном: перемещений {mv_i}, ожидалось 0")

    _, cmp_br, swp_br = bubble_sort([5, 4, 3, 2, 1])
    expect(cmp_br == 10 and swp_br == 10,
           f"bubble на обратном: cmp={cmp_br}, swaps={swp_br}, ожидалось 10/10")

    _, _, swp_s = selection_sort([5, 4, 3, 2, 1])
    expect(swp_s <= 4, f"selection: обменов {swp_s}, ожидалось <= 4")

def check_stability() -> None:

    class _W:
        __slots__ = ("k", "tag")

        def __init__(self, k, tag):
            self.k, self.tag = k, tag

        def __lt__(self, o): return self.k < o.k
        def __gt__(self, o): return self.k > o.k
        def __le__(self, o): return self.k <= o.k
        def __eq__(self, o): return self.k == o.k

    def unwrap(lst):
        return [(w.k, w.tag) for w in lst]

    data = [(2, "a"), (1, "b"), (2, "c"), (1, "d"), (2, "e")]
    ref = sorted(data, key=lambda p: p[0])
    wrapped = [_W(k, t) for k, t in data]

    expect(unwrap(bubble_sort(wrapped)[0]) == ref,
           "bubble_sort должен быть стабильным")
    expect(unwrap(insertion_sort(wrapped)[0]) == ref,
           "insertion_sort должен быть стабильным")
    expect(unwrap(selection_sort(wrapped)[0]) != ref,
           "selection_sort должен быть НЕстабильным")

    big = [(i % 3, f"L{i}") for i in range(200)]
    ref_big = sorted(big, key=lambda p: p[0])
    wrapped_big = [_W(k, t) for k, t in big]

    unstable = any(
        unwrap(quick_sort(wrapped_big, random.Random(s))) != ref_big
        for s in range(5)
    )
    expect(unstable, "quick_sort должен быть НЕстабильным хотя бы на одном seed")

# Сборка проверок
def self_check() -> None:
    checks = [(name, lambda fn=fn: check_algorithm(fn)) for name, fn in ALGORITHMS.items()]
    checks.append(("счётчики", check_counters))
    checks.append(("стабильность", check_stability))
    failed = 0
    print("self_check:")
    for name, check in checks:
        try:
            check()
        except NotImplementedError as err:
            where = traceback.extract_tb(err.__traceback__)[-1].name
            print(f"  {name}: не реализовано — {where} (TODO)")
            failed += 1
        except SelfCheckError as err:
            print(f"  {name}: ОШИБКА — {err}")
            failed += 1
        except Exception:
            print(f"  {name}: ИСКЛЮЧЕНИЕ")
            traceback.print_exc(file=sys.stdout)
            failed += 1
        else:
            print(f"  {name}: OK")
    if failed:
        raise SystemExit(f"self_check: не пройдено разделов — {failed}; "
                         f"замеры выполняются только после всех проверок.")
    print("self_check: OK")


# Бенчмарк

SIZES_QUADRATIC = [500, 1_000, 2_000, 4_000, 8_000]     # для простых сортировок
SIZES_QUICK = [1_000, 3_000, 10_000, 30_000, 100_000]   # для QuickSort
REPEATS = 5


def bench(fn, data: list) -> float:
    fn(list(data))
    times = []
    for _ in range(REPEATS):
        arg = list(data)
        t0 = time.perf_counter()
        fn(arg)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_benchmarks(seed: int) -> None:
    plans = [
        ("bubble_sort", ALGORITHMS["bubble_sort"], SIZES_QUADRATIC),
        ("insertion_sort", ALGORITHMS["insertion_sort"], SIZES_QUADRATIC),
        ("selection_sort", ALGORITHMS["selection_sort"], SIZES_QUADRATIC),
        ("quick_sort", lambda a: quick_sort(a, random.Random(seed)), SIZES_QUICK),
    ]
    for name, fn, sizes in plans:
        print(f"\n{name}:")
        for n in sizes:
            for cls, data in make_inputs(n, seed).items():
                print(f"  n={n:>7}  вход={cls:<13} t={bench(fn, data):.6f} c")

    print("\ncounters (сравнения / обмены):")
    header = f"{'algo':<15}{'n':>7}  {'вход':<14}{'сравнений':>12}{'обменов':>12}"
    print(header)
    print("-" * len(header))
    for n in SIZES_QUADRATIC:
        for cls, data in make_inputs(n, seed).items():
            _, cb, sb = bubble_sort(data)
            _, ci, si = insertion_sort(data)
            _, cs, ss = selection_sort(data)
            print(f"{'bubble':<15}{n:>7}  {cls:<14}{cb:>12}{sb:>12}")
            print(f"{'insertion':<15}{n:>7}  {cls:<14}{ci:>12}{si:>12}")
            print(f"{'selection':<15}{n:>7}  {cls:<14}{cs:>12}{ss:>12}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        classes = ["упорядоченный", "случайный", "обратный"]
        timings: dict[str, dict[str, list[tuple[int, float]]]] = {
            name: {} for name, _, _ in plans
        }
        for name, fn, sizes in plans:
            for n in sizes:
                for cls, data in make_inputs(n, seed).items():
                    timings[name].setdefault(cls, []).append((n, bench(fn, data)))

        fig, axes = plt.subplots(1, 3, figsize=(16, 5), sharey=True)
        for ax, cls in zip(axes, classes):
            for name in timings:
                pts = sorted(timings[name].get(cls, []))
                if pts:
                    xs = [p[0] for p in pts]
                    ys = [p[1] for p in pts]
                    ax.loglog(xs, ys, marker="o", label=name)
            ax.set_title(f"Вход: {cls}")
            ax.set_xlabel("n (log)")
            ax.grid(True, which="both", ls=":")
        axes[0].set_ylabel("время, с (log)")
        axes[-1].legend()
        fig.suptitle("Время сортировок от размера входа (log-log)")
        fig.tight_layout()
        fig.savefig("loglog_all.png", dpi=130)
        print("\nloglog_all.png сохранён")
    except ImportError:
        print("\nmatplotlib не установлен — графики пропущены")

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    stability_demo()
    run_benchmarks(seed)


if __name__ == "__main__":
    main()