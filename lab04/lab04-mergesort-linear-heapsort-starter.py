#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 4. MergeSort, Counting, Radix и HeapSort: оценка производительности — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-04 и правилами использования генеративного ИИ
(docs/ai-verification.md). QuickSort перенесите из собственной ЛР 3.

Запуск: python lab04-mergesort-linear-heapsort-starter.py --variant N
"""
from __future__ import annotations

import argparse
import random
import statistics
import sys
import time
import traceback

# ---------------------------------------------------------------------------
# 1. Сортировки (реализуются вручную; sorted() используется только как эталон)
# ---------------------------------------------------------------------------


def merge(left: list, right: list, key) -> list:
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def merge_sort(a: list, key=lambda x: x) -> list: #сортировка слияниями
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    left = merge_sort(a[:mid], key=key)
    right = merge_sort(a[mid:], key=key)
    return merge(left, right, key)

def counting_sort(a: list[int], key_max: int) -> list[int]: #сортировка подсчётом
    if not a:
        return []
    k = key_max + 1
    counts = [0] * k
    for x in a:
        counts[x] += 1
    for i in range(1, k):
        counts[i] += counts[i - 1]
    out = [0] * len(a)
    for x in reversed(a):
        counts[x] -= 1
        out[counts[x]] = x
    return out

def radix_sort_lsd(a: list[int]) -> list[int]: #сортировка по разряду
    if not a:
        return []
    result = list(a)
    max_val = max(result)
    exp = 1
    while max_val // exp > 0:
        n = len(result)
        counts = [0] * 10
        for x in result:
            counts[(x // exp) % 10] += 1
        for i in range(1, 10):
            counts[i] += counts[i - 1]
        out = [0] * n
        for x in reversed(result):
            d = (x // exp) % 10
            counts[d] -= 1
            out[counts[d]] = x
        result = out
        exp *= 10
    return result

def sift_down(a: list[int], i: int, n: int) -> None:
    while True:
        left = 2 * i + 1
        right = 2 * i + 2
        largest = i
        if left < n and a[left] > a[largest]:
            largest = left
        if right < n and a[right] > a[largest]:
            largest = right
        if largest == i:
            return
        a[i], a[largest] = a[largest], a[i]
        i = largest

def heap_sort(a: list[int]) -> None: #сортировка через дерево
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):
        sift_down(a, i, n)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        sift_down(a, 0, end)

def quick_sort(a: list[int]) -> list[int]: #быстрая сортировка (была в 3 лабе)
    buf = list(a)
    _qs(buf, 0, len(buf) - 1)
    return buf


def _qs(a: list[int], lo: int, hi: int) -> None:
    while lo < hi:
        p = _partition(a, lo, hi)
        if p - lo < hi - p:
            _qs(a, lo, p - 1)
            lo = p + 1
        else:
            _qs(a, p + 1, hi)
            hi = p - 1


def _partition(a: list[int], lo: int, hi: int) -> int:
    rnd = random.Random()
    pivot_idx = rnd.randint(lo, hi)
    a[lo], a[pivot_idx] = a[pivot_idx], a[lo]
    pivot = a[lo]
    i, j = lo + 1, hi
    while i <= j:
        while i <= j and a[i] < pivot:
            i += 1
        while i <= j and a[j] > pivot:
            j -= 1
        if i <= j:
            a[i], a[j] = a[j], a[i]
            i += 1
            j -= 1
    a[lo], a[j] = a[j], a[lo]
    return j

# ---------------------------------------------------------------------------
# 2. Верификация: инварианты + сверка с эталоном sorted()
#    (шаги 1–3 методики docs/ai-verification.md)
# ---------------------------------------------------------------------------


class SelfCheckError(Exception):
    """Нарушен контракт или инвариант реализации."""


def expect(condition: bool, message: str) -> None:
    """Явная проверка вместо assert: assert-ы исчезают при запуске python -O."""
    if not condition:
        raise SelfCheckError(message)


def heap_sorted(a: list[int]) -> list[int]:
    """heap_sort сортирует на месте: проверяется тот список, который ему передали."""
    buf = list(a)
    heap_sort(buf)
    return buf


# Каждая функция возвращает отсортированный список; ключи — целые из [0, 999].
SORTS = {
    "merge_sort": lambda a: merge_sort(a),
    "counting_sort": lambda a: counting_sort(a, key_max=999),
    "radix_sort_lsd": lambda a: radix_sort_lsd(a),
    "heap_sort": lambda a: heap_sorted(a),
    "quick_sort": lambda a: quick_sort(a),
}


def check_sort(fn) -> None:
    """Граничные случаи, инварианты сортировки и сверка с эталоном sorted()."""
    boundary = [
        [],                    # пустой массив
        [7],                   # один элемент
        [0],                   # нулевой ключ
        [5, 5, 5],             # все элементы равны
        [1, 2, 3, 4, 5],       # уже отсортирован
        [5, 4, 3, 2, 1],       # обратный порядок
    ]
    for a in boundary:
        res = fn(list(a))
        expect(isinstance(res, list), f"на {a} возвращён {type(res).__name__}, а не список")
        expect(res == sorted(a), f"на {a} получено {res}, ожидалось {sorted(a)}")

    # Случайные тесты: инвариант перестановки + сверка с эталоном
    rng = random.Random(0)
    for _ in range(200):
        a = [rng.randint(0, 999) for _ in range(rng.randint(0, 60))]
        res = fn(list(a))
        expect(sorted(res) == sorted(a), f"не перестановка входа {a}: получено {res}")
        expect(res == sorted(a), f"расходится с sorted() на {a}: получено {res}")


def check_merge_stability() -> None:
    """Стабильность слияния на парах (ключ, порядковый номер): эталон sorted() стабилен,
    поэтому при равных ключах порядок номеров обязан совпасть."""
    rng = random.Random(0)
    pairs = [(rng.randint(0, 5), i) for i in range(100)]
    got = merge_sort(pairs, key=lambda p: p[0])
    expect(got == sorted(pairs, key=lambda p: p[0]),
           "merge_sort нестабилен: при равных ключах нарушен исходный порядок номеров")

def check_heap_property() -> None:
    """Свойство кучи после построения: a[parent] >= a[child] для всех узлов."""
    rng = random.Random(1)
    for _ in range(50):
        arr = [rng.randint(0, 1000) for _ in range(rng.randint(1, 64))]
        buf = list(arr)
        n = len(buf)
        for i in range(n // 2 - 1, -1, -1):
            sift_down(buf, i, n)
        for parent in range(n):
            left = 2 * parent + 1
            right = 2 * parent + 2
            if left < n:
                expect(buf[parent] >= buf[left],
                       f"куча нарушена: a[{parent}]={buf[parent]} < "
                       f"a[{left}]={buf[left]} на {arr}")
            if right < n:
                expect(buf[parent] >= buf[right],
                       f"куча нарушена: a[{parent}]={buf[parent]} < "
                       f"a[{right}]={buf[right]} на {arr}")


def check_radix_pass_stability() -> None:
    """Устойчивость поразрядного прохода: элементы с одинаковой цифрой
    должны сохранить относительный порядок."""
    rng = random.Random(2)
    for _ in range(50):
        arr = [rng.randint(0, 999) for _ in range(rng.randint(0, 40))]
        exp = rng.choice([1, 10, 100])
        tagged = [(x, i) for i, x in enumerate(arr)]
        counts = [0] * 10
        for x, _ in tagged:
            counts[(x // exp) % 10] += 1
        for i in range(1, 10):
            counts[i] += counts[i - 1]
        out = [None] * len(tagged)
        for x, idx in reversed(tagged):
            d = (x // exp) % 10
            counts[d] -= 1
            out[counts[d]] = (x, idx)
        by_digit: dict[int, list[int]] = {}
        for x, idx in out:
            by_digit.setdefault((x // exp) % 10, []).append(idx)
        for d, idxs in by_digit.items():
            expect(idxs == sorted(idxs),
                   f"radix: устойчивость нарушена для цифры {d} "
                   f"(exp={exp}) на {arr}")

def check_radix_counterexample() -> None:
    """Неустойчивый проход не сохраняет относительный порядок равных цифр,
    устойчивый — сохраняет. Это и есть причина, по которой LSD RadixSort
    обязан использовать устойчивый внутренний проход.
    """
    data = [21, 11, 1]

    def stable_by_digit(a, exp):
        tagged = [(x, i) for i, x in enumerate(a)]
        n = len(tagged)
        counts = [0] * 10
        for x, _ in tagged:
            counts[(x // exp) % 10] += 1
        for i in range(1, 10):
            counts[i] += counts[i - 1]
        out = [None] * n
        for x, idx in reversed(tagged):
            d = (x // exp) % 10
            counts[d] -= 1
            out[counts[d]] = (x, idx)
        return out

    def unstable_by_digit(a, exp):
        tagged = [(x, i) for i, x in enumerate(a)]
        n = len(tagged)
        counts = [0] * 10
        for x, _ in tagged:
            counts[(x // exp) % 10] += 1
        for i in range(1, 10):
            counts[i] += counts[i - 1]
        out = [None] * n
        for x, idx in tagged:
            d = (x // exp) % 10
            counts[d] -= 1
            out[counts[d]] = (x, idx)
        return out

    stable = stable_by_digit(data, 1)
    unstable = unstable_by_digit(data, 1)
    idx_stable = [i for _, i in stable]
    expect(idx_stable == sorted(idx_stable),
           f"устойчивый проход нарушил порядок: {stable}")
    idx_unstable = [i for _, i in unstable]
    expect(idx_unstable != sorted(idx_unstable),
           f"неустойчивый проход не сломал порядок: {unstable}")

def self_check() -> None:
    """Все проверки по разделам; при любой ошибке замеры не выполняются."""
    # fn=fn фиксирует функцию текущего шага цикла (иначе все лямбды увидят последнюю)
    checks = [(name, lambda fn=fn: check_sort(fn)) for name, fn in SORTS.items()]
    checks.append(("стабильность merge_sort", check_merge_stability))
    checks.append(("свойство кучи (max-heap)", check_heap_property))
    checks.append(("устойчивость поразрядного прохода radix", check_radix_pass_stability))
    checks.append(("контрпример неустойчивого radix", check_radix_counterexample))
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
        except Exception:  # noqa: BLE001 — падение реализации тоже результат проверки
            print(f"  {name}: ИСКЛЮЧЕНИЕ")
            traceback.print_exc(file=sys.stdout)
            failed += 1
        else:
            print(f"  {name}: OK")
    if failed:
        raise SystemExit(f"self_check: не пройдено разделов — {failed}; "
                         f"замеры выполняются только после всех проверок.")
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 3. Бенчмарк (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5
SMALL_KEY_MAX = 100        # узкий диапазон: counting уместен
WIDE_KEY_MAX = 10**9       # широкий диапазон: counting теряет смысл (обсудить в отчёте)


def make_datasets(rng: random.Random, n: int) -> dict[str, list[int]]:
    """Массивы разных распределений и диапазонов ключей для размера n."""
    almost = list(range(n))
    for _ in range(max(1, n // 100)):  # ~1 % случайных обменов
        i, j = rng.randrange(n), rng.randrange(n)
        almost[i], almost[j] = almost[j], almost[i]
    return {
        "random_wide": [rng.randint(0, WIDE_KEY_MAX) for _ in range(n)],
        "random_small": [rng.randint(0, SMALL_KEY_MAX) for _ in range(n)],
        "sorted": list(range(n)),
        "reversed": list(range(n, 0, -1)),
        "almost_sorted": almost,
    }


def bench(fn, data: list[int]) -> float:
    """Медиана времени fn на копии data по REPEATS запускам, с прогревом.

    Каждый запуск получает свежую копию: сортировка на месте не должна
    превращать последующие запуски в сортировку уже отсортированного массива.
    """
    fn(list(data))  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        buf = list(data)
        t0 = time.perf_counter()
        fn(buf)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)

def plot_benchmarks(results: dict) -> None:
    """log-log графики по каждому распределению: время (мс) vs n."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("[skip] matplotlib не установлен — графики не строятся")
        return

    datasets = sorted({d for (_, d, _) in results})
    algos = sorted({a for (a, _, _) in results})
    sizes = sorted({n for (_, _, n) in results})

    fig, axes = plt.subplots(
        1, len(datasets),
        figsize=(4 * len(datasets), 5),
        sharex=True, sharey=True,
    )
    if len(datasets) == 1:
        axes = [axes]

    for ax, ds in zip(axes, datasets):
        for alg in algos:
            xs, ys = [], []
            for n in sizes:
                t = results.get((alg, ds, n))
                if t is not None:
                    xs.append(n)
                    ys.append(t * 1000)
            if xs:
                ax.plot(xs, ys, marker="o", label=alg)
        ax.set_title(ds)
        ax.set_xlabel("n")
        ax.set_ylabel("median, ms")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend(fontsize=7)

    fig.suptitle("ЛР4: производительность сортировок (медиана)")
    fig.tight_layout()
    fig.savefig("plots.png", dpi=130)
    print("Графики сохранены: plots.png")

def run_benchmarks(seed: int) -> None:
    rng = random.Random(seed)
    algorithms = [
        ("merge_sort", merge_sort),
        ("counting_sort", lambda a: counting_sort(a, key_max=max(a, default=0))),
        ("radix_sort_lsd", radix_sort_lsd),
        ("heap_sort", heap_sort),
        ("quick_sort (ЛР 3)", quick_sort),
        ("sorted() (эталон)", sorted),
    ]
    results: dict[tuple[str, str, int], float] = {}
    csv_rows: list[dict] = []
    for n in SIZES:
        datasets = make_datasets(rng, n)
        print(f"\nn = {n}:")
        for dist_name, data in datasets.items():
            print(f"  распределение {dist_name}:")
            for algo_name, fn in algorithms:
                if algo_name == "counting_sort" and dist_name == "random_wide":
                    print(f"    {algo_name:>18}: пропуск (диапазон ключей)")
                    continue
                t = bench(fn, data)
                results[(algo_name, dist_name, n)] = t
                csv_rows.append({
                    "dataset": dist_name,
                    "n": n,
                    "algorithm": algo_name,
                    "median_sec": t,
                })
                print(f"    {algo_name:>18}: t = {t:.6f} c")

    import csv
    with open("benchmark_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["dataset", "n", "algorithm", "median_sec"])
        w.writeheader()
        w.writerows(csv_rows)
    print("\nСырые замеры сохранены: benchmark_results.csv")

    plot_benchmarks(results)

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    run_benchmarks(seed)


if __name__ == "__main__":
    main()