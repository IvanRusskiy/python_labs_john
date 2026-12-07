"""CRUD-функции над «базой» студентов в CSV-файле (ЛР9).

Каждая функция принимает path к CSV первым аргументом.
Схема изменяющих операций: загрузить → изменить в памяти → сохранить целиком.

Использует:
  - STUDENT_FIELDS, student_from_dict, validate_student из ЛР8
  - ensure_parent_dir из ЛР4
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from src.lab04.io_txt_csv import ensure_parent_dir
from src.lab08.models import (
    STUDENT_FIELDS,
    student_from_dict,
    validate_student,
)


def ensure_storage(path: str | Path) -> None:
    """Создаёт CSV-файл с заголовком, если его ещё нет.

    Также создаёт недостающие родительские каталоги.
    """
    path = Path(path)
    ensure_parent_dir(path)
    if not path.exists():
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(STUDENT_FIELDS))
            writer.writeheader()


def load_students(path: str | Path) -> list[dict]:
    """Читает всех студентов из CSV.

    Каждая строка проходит через student_from_dict (валидация + gpa → float).
    Если нет заголовка или набор колонок не совпадает — ValueError.
    """
    path = Path(path)
    if not path.exists():
        return []

    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV пустой или без заголовка")

        # проверяем, что заголовок содержит ровно нужные поля
        header = tuple(reader.fieldnames)
        if set(header) != set(STUDENT_FIELDS):
            raise ValueError(
                f"ожидался заголовок {STUDENT_FIELDS}, получен {header}"
            )

        students = []
        for i, row in enumerate(reader, start=2):  # 2 — первая строка данных
            try:
                students.append(student_from_dict(row))
            except (ValueError, KeyError) as exc:
                raise ValueError(f"строка {i}: {exc}") from exc
        return students


def save_students(path: str | Path, students: list[dict]) -> None:
    """Перезаписывает CSV целиком.

    Перед записью каждая запись проверяется через validate_student.
    """
    path = Path(path)
    ensure_parent_dir(path)

    for s in students:
        validate_student(s)

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(STUDENT_FIELDS))
        writer.writeheader()
        for s in students:
            # gpa пишем как число; DictWriter сам превратит в строку
            writer.writerow({
                "fio": s["fio"],
                "birthdate": s["birthdate"],
                "group": s["group"],
                "gpa": s["gpa"],
            })


def add_student(path: str | Path, student: dict) -> None:
    """Добавляет студента в конец файла.

    Перед добавлением валидирует запись.
    Если студент с таким же fio уже есть — ValueError (запрет дубликатов ★).
    """
    validate_student(student)
    ensure_storage(path)

    students = load_students(path)
    for existing in students:
        if existing["fio"] == student["fio"]:
            raise ValueError(f"студент с ФИО '{student['fio']}' уже есть")

    students.append(student)
    save_students(path, students)


def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    """Возвращает всех студентов.

    sort_by:
      None  — без сортировки (как в файле)
      "fio" — по ФИО
      "gpa" — по среднему баллу
    Неизвестное значение — ValueError.
    """
    students = load_students(path)

    if sort_by is None:
        return students
    if sort_by == "fio":
        return sorted(students, key=lambda s: s["fio"])
    if sort_by == "gpa":
        return sorted(students, key=lambda s: s["gpa"])
    raise ValueError(f"неизвестный ключ сортировки: {sort_by!r} (ожидается fio или gpa)")


def find_students(path: str | Path, substr: str) -> list[dict]:
    """Ищет студентов, у которых substr входит в fio (без учёта регистра)."""
    students = load_students(path)
    needle = substr.casefold()
    return [s for s in students if needle in s["fio"].casefold()]


def remove_student(path: str | Path, fio: str) -> int:
    """Удаляет ВСЕ записи с указанным fio. Возвращает число удалённых."""
    students = load_students(path)
    remaining = [s for s in students if s["fio"] != fio]
    removed = len(students) - len(remaining)
    if removed:
        save_students(path, remaining)
    return removed


def update_student(path: str | Path, fio: str, **fields) -> bool:
    """Обновляет поля ПЕРВОЙ записи с таким fio.

    Неизвестный ключ в fields → KeyError.
    Результат валидируется.
    Возвращает True, если запись нашлась, иначе False.
    """
    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(f"неизвестное поле: {key}")

    students = load_students(path)
    found = False
    for i, s in enumerate(students):
        if s["fio"] == fio:
            updated = dict(s)
            updated.update(fields)
            validate_student(updated)
            students[i] = updated
            found = True
            break

    if found:
        save_students(path, students)
    return found


def stats(path: str | Path) -> dict:
    """Собирает статистику по студентам (★).

    Возвращает словарь:
      count, min_gpa, max_gpa, avg_gpa,
      groups (сколько студентов в каждой группе),
      top_5_students (список {"fio", "gpa"} по убыванию gpa).
    """
    students = load_students(path)
    if not students:
        return {
            "count": 0,
            "min_gpa": None,
            "max_gpa": None,
            "avg_gpa": None,
            "groups": {},
            "top_5_students": [],
        }

    gpas = [s["gpa"] for s in students]
    groups: dict[str, int] = {}
    for s in students:
        groups[s["group"]] = groups.get(s["group"], 0) + 1

    top = sorted(students, key=lambda s: s["gpa"], reverse=True)[:5]
    top_5 = [{"fio": s["fio"], "gpa": s["gpa"]} for s in top]

    return {
        "count": len(students),
        "min_gpa": min(gpas),
        "max_gpa": max(gpas),
        "avg_gpa": sum(gpas) / len(gpas),
        "groups": groups,
        "top_5_students": top_5,
    }
