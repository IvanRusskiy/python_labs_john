"""Стек, очередь и проверка скобок (ЛР10).

Стек — на обычном list (вершина = последний элемент).
Очередь — на collections.deque (голова слева).
is_balanced — проверка скобочной последовательности через стек.
"""

from __future__ import annotations

from collections import deque
from typing import Any


# ---------- Стек (LIFO) ----------

def stack_push(st: list, item: Any) -> None:
    """Кладёт элемент на вершину стека."""
    st.append(item)


def stack_pop(st: list) -> Any:
    """Снимает и возвращает верхний элемент.

    Если стек пуст — IndexError с понятным сообщением.
    """
    if not st:
        raise IndexError("stack_pop: стек пуст")
    return st.pop()


def stack_peek(st: list) -> Any | None:
    """Возвращает верхний элемент без удаления.

    Если стек пуст — None.
    """
    if not st:
        return None
    return st[-1]


def stack_is_empty(st: list) -> bool:
    """True, если стек пуст."""
    return len(st) == 0


# ---------- Очередь (FIFO) ----------

def queue_enqueue(q: deque, item: Any) -> None:
    """Добавляет элемент в конец очереди."""
    q.append(item)


def queue_dequeue(q: deque) -> Any:
    """Берёт элемент из начала очереди.

    Если очередь пуста — IndexError.
    """
    if not q:
        raise IndexError("queue_dequeue: очередь пуста")
    return q.popleft()


def queue_peek(q: deque) -> Any | None:
    """Возвращает первый элемент без удаления.

    Если очередь пуста — None.
    """
    if not q:
        return None
    return q[0]


def queue_is_empty(q: deque) -> bool:
    """True, если очередь пуста."""
    return len(q) == 0


# ---------- Скобки через стек ----------

def is_balanced(s: str) -> bool:
    """Проверяет правильность скобочной последовательности.

    Учитываются только (), [], {}. Остальные символы игнорируются.
    Решение — один проход со стеком.
    """
    pairs = {")": "(", "]": "[", "}": "{"}
    st: list[str] = []

    for ch in s:
        if ch in "([{":
            stack_push(st, ch)
        elif ch in ")]}":
            if stack_is_empty(st) or stack_pop(st) != pairs[ch]:
                return False

    return stack_is_empty(st)


# ---------- демо ----------

if __name__ == "__main__":
    st: list = []
    stack_push(st, 1)
    stack_push(st, 2)
    stack_push(st, 3)
    print("стек:", st, "peek =", stack_peek(st))
    print("pop:", stack_pop(st), "→", st)

    q: deque = deque()
    queue_enqueue(q, "A")
    queue_enqueue(q, "B")
    queue_enqueue(q, "C")
    print("очередь:", list(q), "peek =", queue_peek(q))
    print("dequeue:", queue_dequeue(q), "→", list(q))

    for expr in ["([]{})", "([)]", "((", "", "a(b[c]{d}e)f"]:
        print(f"is_balanced({expr!r}) =", is_balanced(expr))
