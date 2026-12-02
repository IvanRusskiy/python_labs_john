# ЛР8 — Модель данных без классов: запись `Student` как словарь

> **Цель:** научиться описывать модель данных без классов — как словарь с фиксированным набором ключей, реализовывать функции-конструкторы и валидацию, сериализовывать/десериализовывать записи в JSON.  
> **Связь:** продолжение работы с файлами и сериализацией из ЛР5. Инициалы для красивого вывода — как в ЛР1.  
> Во втором семестре эта запись станет классом.

Используется `ensure_parent_dir` из `src/lab04/io_txt_csv.py` (ЛР4).

---

## Результат

- `src/lab08/models.py` — модель Student (словарь):
  - константа `STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")`
  - `make_student(fio, birthdate, group, gpa) -> dict`
  - `validate_student(rec) -> None`
  - `student_age(rec, today=None) -> int`
  - `format_student(rec) -> str`
  - `student_to_dict(rec) -> dict` (копия)
  - `student_from_dict(d) -> dict`
  - `update_student(rec, **fields) -> dict` (★)
- `src/lab08/serialize.py` — сериализация:
  - `students_to_json(students, path)`
  - `students_from_json(path, policy="strict"|"skip")`
  - `students_from_csv(path, policy=...)` (★)
- Данные: `data/lab08/students_input.json`, `students_output.json`, `students_bad.json`

Только стандартная библиотека + `ensure_parent_dir` из ЛР4.

---

## Структура

```
python_labs/
├─ src/
│  ├─ lab04/
│  │  └── io_txt_csv.py        # ensure_parent_dir (ЛР4)
│  └─ lab08/
│     ├── models.py
│     ├── serialize.py
│     ├── __init__.py
│     └── README.md
├─ data/
│  └─ lab08/
│     ├── students_input.json
│     ├── students_output.json
│     └── students_bad.json
└─ images/
   └─ lab08/
      ├── format.png            # создание + format_student + age
      ├── to_json.png           # запись в JSON
      ├── from_json.png         # чтение корректного JSON
      ├── bad_strict.png        # ошибка на битой записи (strict)
      └── bad_skip.png          # пропуск битых записей (skip)
```

---

## Запуск (из корня репозитория)

### 1. Создание и форматирование записи

```bash
python3 -c "
from src.lab08.models import make_student, format_student, student_age

s = make_student('Русский Иван Павлович', '2008-04-16', 'БИВТ-26-6-5', 4.5)
print(format_student(s))
print('Возраст:', student_age(s))
"
```

Ожидаемый вывод:

```
Русский И.П. (БИВТ-26-6-5), 18 лет, GPA 4.50
Возраст: 18
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab08/format.png)

### 2. Запись списка в JSON (туда)

```bash
python3 -c "
from src.lab08.models import make_student
from src.lab08.serialize import students_to_json

students = [
    make_student('Русский Иван Павлович', '2008-04-16', 'БИВТ-26-6-5', 4.5),
    make_student('Иванов Пётр Сергеевич', '2007-11-03', 'БИВТ-26-6-1', 3.8),
    make_student('Смирнова Анна Дмитриевна', '2009-01-22', 'БИВТ-26-6-3', 4.9),
]
students_to_json(students, 'data/lab08/students_output.json')
print('Записано')
"
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab08/to_json.png)

### 3. Чтение корректного JSON (обратно)

```bash
python3 -c "
from src.lab08.serialize import students_from_json
from src.lab08.models import format_student

students = students_from_json('data/lab08/students_input.json')
print(f'Загружено: {len(students)}')
for s in students:
    print(' ', format_student(s))
"
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab08/from_json.png)

### 4. Битые данные — политика strict (неверная дата / gpa=7)

```bash
python3 -c "
from src.lab08.serialize import students_from_json
try:
    students_from_json('data/lab08/students_bad.json')
except ValueError as e:
    print('Ошибка:', e)
"
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab08/bad_strict.png)

### 5. Битые данные — политика skip

```bash
python3 -c "
from src.lab08.serialize import students_from_json
from src.lab08.models import format_student

students = students_from_json('data/lab08/students_bad.json', policy='skip')
print(f'Успешно загружено: {len(students)}')
for s in students:
    print(' ', format_student(s))
"
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab08/bad_skip.png)

### 6. Демо внутри модулей (по желанию)

```bash
python3 -m src.lab08.models
python3 -m src.lab08.serialize
```

---

## Описание функций

### A. Модель (`models.py`)

| Поле        | Тип     | Правила |
|-------------|---------|---------|
| `fio`       | `str`   | непустая, ровно 3 слова (Фамилия Имя Отчество) |
| `birthdate` | `str`   | `YYYY-MM-DD`, дата существует, не в будущем |
| `group`     | `str`   | непустая |
| `gpa`       | `float` | `0 ≤ gpa ≤ 5`, `int` допустим, `bool` запрещён |

- `make_student` — конструктор: создаёт словарь и сразу валидирует.
- `validate_student` — проверяет готовый словарь (набор ключей + значения).
- `student_age` — полных лет; если день рождения ещё не наступил — минус 1.
- `format_student` — `Русский И.П. (БИВТ-26-6-5), 18 лет, GPA 4.50`.
- `student_to_dict` — **копия** записи (исходник не меняется).
- `student_from_dict` — берёт нужные ключи, приводит `gpa` к `float`, валидирует.
- `update_student` (★) — возвращает **новую** запись с изменёнными полями.

### B. Сериализация (`serialize.py`)

- `students_to_json` — список → JSON (`ensure_ascii=False`, `indent=2`).
- `students_from_json` — JSON → список; каждая запись проходит через `student_from_dict`.
- `students_from_csv` (★) — CSV → список (заголовок `fio,birthdate,group,gpa`).  
  `gpa` из CSV приходит строкой — преобразование внутри `student_from_dict`.

**Политика битых записей:**

| policy   | Поведение |
|----------|-----------|
| `strict` | первая ошибка → `ValueError` с номером записи и причиной (по умолчанию) |
| `skip`   | битые записи пропускаются, в консоль — сколько и почему |

---

## Политики ошибок

| Случай | Поведение |
|--------|-----------|
| Неверный набор ключей | `ValueError` |
| Пустой `fio` / `group` | `ValueError` |
| ФИО не из 3 слов | `ValueError` |
| Несуществующая дата (`2003-02-30`) | `ValueError` |
| Дата в будущем | `ValueError` |
| `gpa` вне 0…5 или `bool` | `ValueError` |
| Файл не найден | `FileNotFoundError` |
| Пустой / не-массив JSON | `ValueError` |

---

## Пример JSON

**Вход** (`students_input.json`):

```json
[
  {
    "fio": "Русский Иван Павлович",
    "birthdate": "2008-04-16",
    "group": "БИВТ-26-6-5",
    "gpa": 4.5
  },
  {
    "fio": "Иванов Пётр Сергеевич",
    "birthdate": "2007-11-03",
    "group": "БИВТ-26-6-1",
    "gpa": 3.8
  }
]
```

**Битый** (`students_bad.json`) содержит:
- несуществующую дату `2003-02-30`
- `gpa = 7.0`

---

## Зависимости

- Стандартная библиотека Python (`json`, `csv`, `datetime`, `pathlib`)
- `src.lab04.io_txt_csv.ensure_parent_dir` (ЛР4)
