# ЛР10 — Структуры данных: Stack, Queue, Linked List и бенчмарки

> **Цель:** реализовать стек, очередь и односвязный список без классов (кроме `Node`),  
> сравнить производительность и понять разницу O(1) vs O(n).  
> **Связь:** бенчмарки через `timeit` + `write_csv` из ЛР4.

---

## Результат

- `src/lab10/structures.py` — стек, очередь, `is_balanced`
- `src/lab10/linked_list.py` — `Node` + функции `ll_*` (+ ★ `ll_middle`, `ll_has_cycle`)
- `src/lab10/bench.py` — замеры `list` vs `deque` / `ll_prepend`
- `data/lab10/bench.csv` — результаты бенчмарка

---

## Структура

```
python_labs/
├─ src/
│  ├─ lab04/io_txt_csv.py     # write_csv
│  └─ lab10/
│     ├── structures.py
│     ├── linked_list.py
│     ├── bench.py
│     ├── __init__.py
│     └── README.md
├─ data/
│  └─ lab10/
│     └── bench.csv
└─ images/
   └─ lab10/
      ├── stack_queue.png
      ├── balanced.png
      ├── linked.png
      ├── reverse.png
      └── bench.png
```

---

## Краткая теория

| Структура | Принцип | Быстрые операции |
|-----------|---------|------------------|
| **Стек** | LIFO (последний пришёл — первый ушёл) | push/pop с конца — O(1) |
| **Очередь** | FIFO (первый пришёл — первый ушёл) | у `deque` — O(1) с обоих концов |
| **Связный список** | узлы связаны ссылками | вставка в начало — O(1), доступ по индексу — O(n) |

**Важно про голову:** `ll_prepend` создаёт новый первый узел, поэтому всегда:
```python
head = ll_prepend(head, x)
```

---

## Запуск (из корня репозитория)

### 1. Стек и очередь

```bash
python3 -m src.lab10.structures
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab10/stack_queue.png)

### 2. Проверка скобок

```bash
python3 -c "
from src.lab10.structures import is_balanced
for s in ['([]{})', '([)]', '((', '', 'a(b[c]{d}e)f']:
    print(repr(s), '→', is_balanced(s))
"
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab10/balanced.png)

### 3. Связный список

```bash
python3 -m src.lab10.linked_list
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab10/linked.png)

### 4. Reverse до/после

```bash
python3 -c "
from src.lab10.linked_list import ll_from_list, ll_repr, ll_reverse
head = ll_from_list([1, 2, 3, 4])
print('до:   ', ll_repr(head))
head = ll_reverse(head)
print('после:', ll_repr(head))
"
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab10/reverse.png)

### 5. Бенчмарк

```bash
python3 -m src.lab10.bench
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab10/bench.png)

---

## Описание функций

### A. Стек (`structures.py`)

| Функция | Что делает |
|---------|------------|
| `stack_push(st, item)` | положить на вершину |
| `stack_pop(st)` | снять верхний (пустой → `IndexError`) |
| `stack_peek(st)` | посмотреть верхний без удаления (`None` если пуст) |
| `stack_is_empty(st)` | пуст ли стек |

Вершина = `st[-1]`. Создание: `st = []`.

### B. Очередь

| Функция | Что делает |
|---------|------------|
| `queue_enqueue(q, item)` | добавить в конец |
| `queue_dequeue(q)` | взять из начала (пустая → `IndexError`) |
| `queue_peek(q)` | посмотреть первый (`None` если пуста) |
| `queue_is_empty(q)` | пуста ли очередь |

Создание: `q = deque()`.

### C. `is_balanced(s)`

Один проход со стеком. Скобки `()[]{}`. Остальные символы игнорируются.

### D. Связный список (`linked_list.py`)

| Функция | Сложность | Что делает |
|---------|-----------|------------|
| `ll_from_list(values)` | O(n) | list → связный список |
| `ll_to_list(head)` | O(n) | обратно в list |
| `ll_length(head)` | O(n) | длина |
| `ll_prepend(head, v)` | **O(1)** | вставка в начало, возвращает новую голову |
| `ll_append(head, v)` | O(n) | вставка в конец |
| `ll_insert(head, idx, v)` | O(n) | вставка по индексу |
| `ll_remove(head, value)` | O(n) | удалить первое вхождение |
| `ll_reverse(head)` | O(n) | разворот на месте (3 указателя) |
| `ll_repr(head)` | O(n) | `[1] -> [2] -> None` |
| `ll_middle(head)` ★ | O(n) | средний узел (два указателя) |
| `ll_has_cycle(head)` ★ | O(n) | цикл? (Флойд) |

---

## Выводы по бенчмаркам

**Почему `list.pop(0)` медленный**

При удалении первого элемента все остальные сдвигаются влево.  
Это O(n) на каждый вызов. При n = 100 000 получается ~n²/2 операций — очень медленно.  
У `deque.popleft()` удаление слева — O(1).

**Почему `ll_prepend` не замедляется с ростом n**

Вставка в начало связного списка — это создание одного узла и одна ссылка.  
Не нужно сдвигать остальные элементы. Сложность всегда O(1), независимо от длины списка.  
У `list.insert(0, x)` наоборот — каждый раз сдвиг всех элементов, O(n).

---

## Зависимости

- Стандартная библиотека (`collections.deque`, `timeit`)
- `src.lab04.io_txt_csv.write_csv` — для `bench.csv`
