"""Односвязный список (ЛР10).

Единственный класс — Node (только __init__).
Все операции — функции. Функции, которые могут сменить голову,
возвращают новую голову: head = ll_prepend(head, x).
"""

from __future__ import annotations

from typing import Any


class Node:
    """Узел односвязного списка: value + ссылка на следующий."""

    def __init__(self, value: Any, next: Node | None = None) -> None:
        self.value = value
        self.next = next


def ll_from_list(values: list) -> Node | None:
    """Собирает связный список из обычного list. [] → None."""
    head: Node | None = None
    tail: Node | None = None
    for v in values:
        node = Node(v)
        if head is None:
            head = tail = node
        else:
            assert tail is not None
            tail.next = node
            tail = node
    return head


def ll_to_list(head: Node | None) -> list:
    """Значения от головы к хвосту → обычный list."""
    result = []
    cur = head
    while cur is not None:
        result.append(cur.value)
        cur = cur.next
    return result


def ll_length(head: Node | None) -> int:
    """Количество узлов."""
    n = 0
    cur = head
    while cur is not None:
        n += 1
        cur = cur.next
    return n


def ll_prepend(head: Node | None, value: Any) -> Node:
    """Добавляет элемент в начало за O(1). Возвращает новую голову."""
    return Node(value, head)


def ll_append(head: Node | None, value: Any) -> Node:
    """Добавляет элемент в конец. O(n). Возвращает голову."""
    node = Node(value)
    if head is None:
        return node
    cur = head
    while cur.next is not None:
        cur = cur.next
    cur.next = node
    return head


def ll_insert(head: Node | None, idx: int, value: Any) -> Node:
    """Вставляет value по индексу idx.

    idx == 0 — в начало, idx == length — в конец.
    Индекс вне [0, length] → IndexError.
    """
    length = ll_length(head)
    if idx < 0 or idx > length:
        raise IndexError(f"ll_insert: индекс {idx} вне диапазона [0, {length}]")

    if idx == 0:
        return ll_prepend(head, value)

    cur = head
    for _ in range(idx - 1):
        assert cur is not None
        cur = cur.next
    assert cur is not None
    cur.next = Node(value, cur.next)
    return head  # type: ignore[return-value]


def ll_remove(head: Node | None, value: Any) -> Node | None:
    """Удаляет первое вхождение value.

    Если значения нет — ValueError (как list.remove).
    """
    if head is None:
        raise ValueError(f"ll_remove: значение {value!r} не найдено")

    if head.value == value:
        return head.next

    prev = head
    cur = head.next
    while cur is not None:
        if cur.value == value:
            prev.next = cur.next
            return head
        prev = cur
        cur = cur.next

    raise ValueError(f"ll_remove: значение {value!r} не найдено")


def ll_reverse(head: Node | None) -> Node | None:
    """Разворачивает список на месте (три указателя). Возвращает новую голову."""
    prev: Node | None = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def ll_repr(head: Node | None) -> str:
    """Строковое представление: [1] -> [2] -> [3] -> None"""
    if head is None:
        return "None"
    parts = []
    cur = head
    while cur is not None:
        parts.append(f"[{cur.value}]")
        cur = cur.next
    return " -> ".join(parts) + " -> None"


# ---------- ★ дополнительные ----------

def ll_middle(head: Node | None) -> Node | None:
    """Средний узел за один проход (медленный + быстрый указатель)."""
    if head is None:
        return None
    slow: Node | None = head
    fast: Node | None = head
    while fast is not None and fast.next is not None:
        assert slow is not None
        slow = slow.next
        fast = fast.next.next
    return slow


def ll_has_cycle(head: Node | None) -> bool:
    """Есть ли цикл (алгоритм Флойда, без множества посещённых)."""
    slow = head
    fast = head
    while fast is not None and fast.next is not None:
        assert slow is not None
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


# ---------- демо ----------

if __name__ == "__main__":
    head = ll_from_list([1, 2, 3, 4])
    print("from_list:", ll_repr(head))
    print("to_list:", ll_to_list(head), "length:", ll_length(head))

    head = ll_prepend(head, 0)
    print("prepend 0:", ll_repr(head))

    head = ll_append(head, 5)
    print("append 5:", ll_repr(head))

    head = ll_insert(head, 2, 99)
    print("insert 99 at 2:", ll_repr(head))

    head = ll_remove(head, 99)
    print("remove 99:", ll_repr(head))

    print("before reverse:", ll_repr(head))
    head = ll_reverse(head)
    print("after reverse:", ll_repr(head))

    mid = ll_middle(ll_from_list([1, 2, 3, 4, 5]))
    print("middle of [1..5]:", mid.value if mid else None)
