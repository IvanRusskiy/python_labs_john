"""Модель Student — запись-словарь с фиксированным набором полей.

ЛР8: описание данных без классов, конструктор, валидация, возраст,
форматирование и (де)сериализация отдельной записи.
"""

from __future__ import annotations

from datetime import date
from typing import Any


STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def _check_fio(fio: Any) -> str:
    if not isinstance(fio, str):
        raise ValueError("fio: ожидается строка")
    fio = fio.strip()
    if not fio:
        raise ValueError("fio: пустая строка")
    # ФИО должно состоять ровно из трёх частей (Фамилия Имя Отчество)
    parts = fio.split()
    if len(parts) != 3:
        raise ValueError("fio: ожидается Фамилия Имя Отчество (ровно 3 слова)")
    return fio


def _check_group(group: Any) -> str:
    if not isinstance(group, str):
        raise ValueError("group: ожидается строка")
    group = group.strip()
    if not group:
        raise ValueError("group: пустая строка")
    return group


def _check_birthdate(birthdate: Any, *, allow_future: bool = False) -> str:
    if not isinstance(birthdate, str):
        raise ValueError("birthdate: ожидается строка в формате YYYY-MM-DD")
    birthdate = birthdate.strip()
    try:
        d = date.fromisoformat(birthdate)
    except ValueError as exc:
        raise ValueError(
            f"birthdate: некорректная дата '{birthdate}' (нужен YYYY-MM-DD и существующий день)"
        ) from exc
    if not allow_future and d > date.today():
        raise ValueError("birthdate: дата рождения не может быть в будущем")
    return birthdate


def _check_gpa(gpa: Any) -> float:
    # bool — подкласс int, поэтому явно запрещаем
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("gpa: ожидается число (int или float), не bool")
    value = float(gpa)
    if not (0.0 <= value <= 5.0):
        raise ValueError("gpa: значение должно быть в диапазоне 0…5")
    return value


def make_student(fio: str, birthdate: str, group: str, gpa: float | int) -> dict:
    """Создаёт запись Student и сразу проверяет все поля.

    Возвращает словарь ровно с ключами из STUDENT_FIELDS.
    При любой ошибке поднимает ValueError с понятным сообщением.
    """
    return {
        "fio": _check_fio(fio),
        "birthdate": _check_birthdate(birthdate),
        "group": _check_group(group),
        "gpa": _check_gpa(gpa),
    }


def validate_student(rec: dict) -> None:
    """Проверяет, что словарь — корректная запись Student.

    - набор ключей точно совпадает с STUDENT_FIELDS
    - каждое значение проходит те же проверки, что и в make_student
    При ошибке — ValueError.
    """
    if not isinstance(rec, dict):
        raise ValueError("ожидается словарь")

    if set(rec.keys()) != set(STUDENT_FIELDS):
        raise ValueError(
            f"набор ключей должен быть ровно {STUDENT_FIELDS}, "
            f"получено {tuple(rec.keys())}"
        )

    # Прогоняем значения через те же проверки
    _check_fio(rec["fio"])
    _check_birthdate(rec["birthdate"])
    _check_group(rec["group"])
    _check_gpa(rec["gpa"])


def student_age(rec: dict, today: date | None = None) -> int:
    """Возвращает полное количество лет на дату today (по умолчанию — сегодня).

    Если день рождения в этом году ещё не наступил — возраст уменьшается на 1.
    """
    validate_student(rec)
    born = date.fromisoformat(rec["birthdate"])
    if today is None:
        today = date.today()

    years = today.year - born.year
    # Если день рождения ещё не прошёл в текущем году
    if (today.month, today.day) < (born.month, born.day):
        years -= 1
    return years


def format_student(rec: dict) -> str:
    """Красивое представление записи.

    Пример:
        Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30
    """
    validate_student(rec)
    parts = rec["fio"].split()
    # Фамилия + инициалы И.О.
    short = f"{parts[0]} {parts[1][0]}.{parts[2][0]}."
    age = student_age(rec)
    return f"{short} ({rec['group']}), {age} лет, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    """Возвращает копию записи (для безопасной сериализации).

    Исходный словарь не изменяется.
    """
    validate_student(rec)
    return {
        "fio": rec["fio"],
        "birthdate": rec["birthdate"],
        "group": rec["group"],
        "gpa": float(rec["gpa"]),
    }


def student_from_dict(d: dict) -> dict:
    """Собирает запись Student из произвольного словаря.

    Берёт только нужные ключи, приводит gpa к float и валидирует.
    """
    if not isinstance(d, dict):
        raise ValueError("ожидается словарь")

    # Берём только известные поля (лишние игнорируем)
    try:
        fio = d["fio"]
        birthdate = d["birthdate"]
        group = d["group"]
        gpa = d["gpa"]
    except KeyError as exc:
        raise ValueError(f"отсутствует обязательное поле: {exc}") from exc

    # gpa из JSON/CSV может прийти строкой — приводим
    if isinstance(gpa, str):
        try:
            gpa = float(gpa.replace(",", "."))
        except ValueError as exc:
            raise ValueError(f"gpa: не удалось преобразовать '{gpa}' в число") from exc

    return make_student(fio, birthdate, group, gpa)


def update_student(rec: dict, **fields) -> dict:
    """Возвращает новую запись с изменёнными полями (★).

    Исходная запись не меняется.
    Неизвестный ключ → KeyError.
    Неверное значение → ValueError (через валидацию).
    """
    validate_student(rec)
    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(f"неизвестное поле: {key}")

    new_rec = student_to_dict(rec)
    new_rec.update(fields)
    # повторная валидация уже готовой записи
    validate_student(new_rec)
    return new_rec


# --- небольшая самопроверка при запуске файла напрямую ---
if __name__ == "__main__":
    s = make_student(
        "Русский Иван Павлович",
        "2008-04-16",
        "БИВТ-26-6-5",
        4.5,
    )
    print(format_student(s))
    print("возраст:", student_age(s))
    print("копия:", student_to_dict(s))
