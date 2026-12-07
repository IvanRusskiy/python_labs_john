# ЛР9 — «База данных» на CSV: CRUD-функции и CLI

> **Цель:** реализовать простейшее хранилище студентов на CSV, отработать CRUD
> (Create / Read / Update / Delete) и консольную утилиту.  
> **Связь:** запись `Student` и валидация из ЛР8, `ensure_parent_dir` из ЛР4,
> argparse из ЛР6.

---

## Результат

- `src/lab09/group.py` — функции хранилища и CRUD:
  - `ensure_storage`, `load_students`, `save_students`
  - `add_student`, `list_students`, `find_students`, `remove_student`, `update_student`
  - `stats` (★) — аналитика по группе
- `src/lab09/cli_students.py` — CLI с подкомандами `add`, `list`, `find`, `remove`, `update`, `stats`
- `data/lab09/students.csv` — «база данных»

Только стандартная библиотека + функции из ЛР4 и ЛР8. Без `class`.

---

## Структура

```
python_labs/
├─ src/
│  ├─ lab04/io_txt_csv.py      # ensure_parent_dir
│  ├─ lab08/models.py          # Student, validate, format, student_from_dict
│  └─ lab09/
│     ├── group.py
│     ├── cli_students.py
│     ├── __init__.py
│     └── README.md
├─ data/
│  └─ lab09/
│     └── students.csv
└─ images/
   └─ lab09/
      ├── add.png
      ├── list.png
      ├── list_sort.png
      ├── find.png
      ├── update.png
      ├── remove.png
      ├── bad_gpa.png
      └── stats.png
```

---

## Запуск (из корня репозитория)

Общий вид:

```bash
python3 -m src.lab09.cli_students <подкоманда> [параметры]
```

По умолчанию база — `data/lab09/students.csv`.  
Можно указать другую: `--db путь/к/файлу.csv`.

### 1. Добавление студента

```bash
python3 -m src.lab09.cli_students add \
  --fio "Козлов Алексей Игоревич" \
  --birthdate 2008-06-15 \
  --group БИВТ-26-6-2 \
  --gpa 4.2
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab09/add.png)

### 2. Список без сортировки

```bash
python3 -m src.lab09.cli_students list
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab09/list.png)

### 3. Список с сортировкой по GPA

```bash
python3 -m src.lab09.cli_students list --sort gpa
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab09/list_sort.png)

### 4. Поиск по подстроке в ФИО

```bash
python3 -m src.lab09.cli_students find --q иван
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab09/find.png)

### 5. Обновление GPA

```bash
python3 -m src.lab09.cli_students update \
  --fio "Иванов Пётр Сергеевич" \
  --gpa 4.1
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab09/update.png)

### 6. Удаление

```bash
python3 -m src.lab09.cli_students remove --fio "Козлов Алексей Игоревич"
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab09/remove.png)

### 7. Ошибка: неверный GPA

```bash
python3 -m src.lab09.cli_students add \
  --fio "Тестов Тест Тестович" \
  --birthdate 2008-01-01 \
  --group БИВТ-26-6-1 \
  --gpa 7.0
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab09/bad_gpa.png)

### 8. Статистика (★)

```bash
python3 -m src.lab09.cli_students stats
```

![](https://github.com/IvanRusskiy/python_labs_john/blob/main/images/lab09/stats.png)

---

## Описание функций (`group.py`)

### Служебные

| Функция | Что делает |
|---------|------------|
| `ensure_storage(path)` | Создаёт файл с заголовком `fio,birthdate,group,gpa`, если его нет |
| `load_students(path)` | Читает CSV → список словарей через `student_from_dict` |
| `save_students(path, students)` | Перезаписывает файл целиком |

### CRUD

| Функция | Что делает |
|---------|------------|
| `add_student(path, student)` | Валидирует и добавляет; дубликат fio → `ValueError` |
| `list_students(path, sort_by=None)` | Все студенты; `sort_by` ∈ `{None, "fio", "gpa"}` |
| `find_students(path, substr)` | Поиск по подстроке в fio **без учёта регистра** |
| `remove_student(path, fio)` | Удаляет **все** записи с таким fio, возвращает число |
| `update_student(path, fio, **fields)` | Обновляет **первую** запись; возвращает `True`/`False` |
| `stats(path)` (★) | count, min/max/avg GPA, группы, топ-5 |

Схема изменяющих операций: **загрузить → изменить в памяти → сохранить целиком**.  
CSV не умеет править одну строку на месте.

---

## Политики ошибок

| Случай | Поведение |
|--------|-----------|
| Неверный gpa / дата / fio | `ValueError`, в CLI — сообщение в stderr, код 1 |
| Дубликат fio при add | `ValueError` |
| Неизвестный ключ при update | `KeyError` |
| Неизвестный `--sort` | `ValueError` |
| Файл не найден при load | возвращается пустой список (или создаётся при ensure) |

---

## Пример итогового `students.csv`

```csv
fio,birthdate,group,gpa
Русский Иван Павлович,2008-04-16,БИВТ-26-6-5,4.5
Иванов Пётр Сергеевич,2007-11-03,БИВТ-26-6-1,4.1
Смирнова Анна Дмитриевна,2009-01-22,БИВТ-26-6-3,4.9
```

---

## Зависимости

- Стандартная библиотека (`csv`, `argparse`, `pathlib`, `sys`)
- `src.lab04.io_txt_csv.ensure_parent_dir`
- `src.lab08.models` — `STUDENT_FIELDS`, `make_student`, `validate_student`,
  `student_from_dict`, `format_student`
