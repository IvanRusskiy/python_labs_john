"""Бенчмарки структур данных (ЛР10).

Сравниваем:
  - list.pop(0)  vs  deque.popleft()
  - list.insert(0, x)  vs  ll_prepend

Результат: таблица в консоль + data/lab10/bench.csv
"""

from __future__ import annotations

import sys
import timeit
from collections import deque
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


def bench_queue_list(n: int) -> float:
    """n раз list.pop(0)."""
    setup = f"lst = list(range({n}))"
    stmt = "lst.pop(0)"
    return timeit.timeit(stmt, setup=setup, number=n)


def bench_queue_deque(n: int) -> float:
    """n раз deque.popleft()."""
    setup = f"from collections import deque; q = deque(range({n}))"
    stmt = "q.popleft()"
    return timeit.timeit(stmt, setup=setup, number=n)


def bench_insert_list(n: int) -> float:
    """n раз list.insert(0, x)."""
    setup = "lst = []"
    stmt = "lst.insert(0, 1)"
    return timeit.timeit(stmt, setup=setup, number=n)


def bench_prepend_ll(n: int) -> float:
    """n раз head = ll_prepend(head, x)."""
    setup = (
        "from src.lab10.linked_list import ll_prepend\n"
        "head = None"
    )
    stmt = "head = ll_prepend(head, 1)"
    return timeit.timeit(stmt, setup=setup, number=n)


def main() -> None:
    sizes = [10_000, 100_000]
    rows = [["operation", "n", "list_sec", "other_sec", "ratio"]]

    print(f"{'operation':<22} {'n':>8} {'list':>12} {'deque/ll':>12} {'ratio':>8}")
    print("-" * 66)

    for n in sizes:
        t_list = bench_queue_list(n)
        t_dq = bench_queue_deque(n)
        ratio = t_list / t_dq if t_dq > 0 else float("inf")
        print(f"{'queue pop(0)/popleft':<22} {n:>8} {t_list:>12.6f} {t_dq:>12.6f} {ratio:>8.1f}x")
        rows.append(["queue_pop", str(n), f"{t_list:.6f}", f"{t_dq:.6f}", f"{ratio:.1f}"])

    for n in sizes:
        t_list = bench_insert_list(n)
        t_ll = bench_prepend_ll(n)
        ratio = t_list / t_ll if t_ll > 0 else float("inf")
        print(f"{'insert(0)/ll_prepend':<22} {n:>8} {t_list:>12.6f} {t_ll:>12.6f} {ratio:>8.1f}x")
        rows.append(["insert_front", str(n), f"{t_list:.6f}", f"{t_ll:.6f}", f"{ratio:.1f}"])

    out = Path("data/lab10/bench.csv")
    write_csv(rows, out)
    print(f"\nРезультаты сохранены в {out}")


if __name__ == "__main__":
    main()
