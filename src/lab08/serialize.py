"""Сериализация списка записей Student в JSON и обратно.

Использует ensure_parent_dir из ЛР4 и student_from_dict / student_to_dict из models.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Добавляем корень репозитория в sys.path, чтобы импорты работали
# как при запуске из корня, так и изнутри src/
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from src.lab04.io_txt_csv import ensure_parent_dir  # noqa: E402
from src.lab08.models import student_from_dict, student_to_dict  # noqa: E402


def students_to_json(students: list[dict], path: str | Path) -> None:
    """Сохраняет список записей Student в JSON-файл.

    Формат: массив объектов, ensure_ascii=False, indent=2.
    Перед записью создаёт родительские директории (ensure_parent_dir).
    """
    data = [student_to_dict(s) for s in students]
    target = Path(path)
    ensure_parent_dir(target)
    with target.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")  # удобный перевод строки в конце файла


def students_from_json(path: str | Path, *, policy: str = "strict") -> list[dict]:
    """Читает JSON-массив и превращает каждый объект в запись Student.

    policy:
      - "strict" (по умолчанию) — при первой же ошибке поднимает ValueError
        с номером записи и причиной;
      - "skip" — битые записи пропускаются, в консоль пишется, сколько
        и почему пропущено.
    """
    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"файл не найден: {source}")

    text = source.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError("пустой JSON")

    raw = json.loads(text)
    if not isinstance(raw, list):
        raise ValueError("ожидается JSON-массив объектов")

    result: list[dict] = []
    skipped: list[str] = []

    for i, item in enumerate(raw):
        try:
            student = student_from_dict(item)
            result.append(student)
        except (ValueError, TypeError, KeyError) as exc:
            msg = f"запись #{i}: {exc}"
            if policy == "strict":
                raise ValueError(msg) from exc
            skipped.append(msg)

    if policy == "skip" and skipped:
        print(f"Пропущено записей: {len(skipped)}")
        for line in skipped:
            print("  -", line)

    return result


def students_from_csv(path: str | Path, *, policy: str = "strict") -> list[dict]:
    """Читает студентов из CSV (заголовок fio,birthdate,group,gpa) (★).

    gpa приходит строкой — преобразование происходит внутри student_from_dict.
    """
    import csv

    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"файл не найден: {source}")

    with source.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV пустой или без заголовка")

        result: list[dict] = []
        skipped: list[str] = []

        for i, row in enumerate(reader):
            try:
                student = student_from_dict(row)
                result.append(student)
            except (ValueError, TypeError, KeyError) as exc:
                msg = f"строка #{i + 1}: {exc}"
                if policy == "strict":
                    raise ValueError(msg) from exc
                skipped.append(msg)

        if policy == "skip" and skipped:
            print(f"Пропущено строк: {len(skipped)}")
            for line in skipped:
                print("  -", line)

        return result


if __name__ == "__main__":
    # Небольшой демо-запуск
    from src.lab08.models import make_student, format_student

    demo = [
        make_student("Русский Иван Павлович", "2008-04-16", "БИВТ-26-6-5", 4.5),
        make_student("Иванов Пётр Сергеевич", "2007-11-03", "БИВТ-26-6-1", 3.8),
    ]
    out = Path("data/lab08/students_output.json")
    students_to_json(demo, out)
    print("Записано в", out)

    loaded = students_from_json(out)
    for s in loaded:
        print(format_student(s))
