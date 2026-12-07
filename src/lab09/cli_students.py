"""CLI-утилита для работы со студентами (ЛР9).

Подкоманды: add, list, find, remove, update, stats.
Общий параметр --db (путь к CSV, по умолчанию data/lab09/students.csv).

Запуск из корня репозитория:
  python3 -m src.lab09.cli_students list --sort gpa
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from src.lab08.models import format_student, make_student
from src.lab09.group import (
    add_student,
    find_students,
    list_students,
    remove_student,
    stats,
    update_student,
)


DEFAULT_DB = "data/lab09/students.csv"


def cmd_add(args: argparse.Namespace) -> None:
    student = make_student(args.fio, args.birthdate, args.group, args.gpa)
    add_student(args.db, student)
    print(f"Добавлен: {format_student(student)}")


def cmd_list(args: argparse.Namespace) -> None:
    students = list_students(args.db, sort_by=args.sort)
    if not students:
        print("Список пуст")
        return
    for s in students:
        print(format_student(s))


def cmd_find(args: argparse.Namespace) -> None:
    found = find_students(args.db, args.q)
    if not found:
        print("Ничего не найдено")
        return
    for s in found:
        print(format_student(s))


def cmd_remove(args: argparse.Namespace) -> None:
    n = remove_student(args.db, args.fio)
    print(f"Удалено записей: {n}")


def cmd_update(args: argparse.Namespace) -> None:
    fields = {}
    if args.gpa is not None:
        fields["gpa"] = args.gpa
    if args.group is not None:
        fields["group"] = args.group
    if args.birthdate is not None:
        fields["birthdate"] = args.birthdate

    if not fields:
        print("Не указано ни одного поля для обновления", file=sys.stderr)
        sys.exit(1)

    ok = update_student(args.db, args.fio, **fields)
    if ok:
        print(f"Обновлён: {args.fio}")
    else:
        print(f"Студент не найден: {args.fio}", file=sys.stderr)
        sys.exit(1)


def cmd_stats(args: argparse.Namespace) -> None:
    data = stats(args.db)
    print(f"Всего студентов: {data['count']}")
    if data["count"] == 0:
        return
    print(f"GPA: min={data['min_gpa']:.2f}, max={data['max_gpa']:.2f}, avg={data['avg_gpa']:.2f}")
    print("По группам:")
    for group, count in sorted(data["groups"].items()):
        print(f"  {group}: {count}")
    print("Топ-5 по GPA:")
    for item in data["top_5_students"]:
        print(f"  {item['fio']}: {item['gpa']:.2f}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="CRUD-утилита для работы со студентами (CSV-хранилище)"
    )
    parser.add_argument(
        "--db",
        default=DEFAULT_DB,
        help=f"путь к CSV-файлу (по умолчанию {DEFAULT_DB})",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # add
    p_add = sub.add_parser("add", help="добавить студента")
    p_add.add_argument("--fio", required=True, help="ФИО (Фамилия Имя Отчество)")
    p_add.add_argument("--birthdate", required=True, help="дата рождения YYYY-MM-DD")
    p_add.add_argument("--group", required=True, help="группа")
    p_add.add_argument("--gpa", required=True, type=float, help="средний балл 0…5")

    # list
    p_list = sub.add_parser("list", help="показать всех студентов")
    p_list.add_argument(
        "--sort",
        choices=["fio", "gpa"],
        default=None,
        help="сортировка: fio или gpa",
    )

    # find
    p_find = sub.add_parser("find", help="поиск по подстроке в ФИО")
    p_find.add_argument("--q", required=True, help="подстрока для поиска")

    # remove
    p_remove = sub.add_parser("remove", help="удалить студента(ов) по ФИО")
    p_remove.add_argument("--fio", required=True, help="ФИО для удаления")

    # update
    p_update = sub.add_parser("update", help="обновить поля студента")
    p_update.add_argument("--fio", required=True, help="ФИО студента")
    p_update.add_argument("--gpa", type=float, default=None, help="новый GPA")
    p_update.add_argument("--group", default=None, help="новая группа")
    p_update.add_argument("--birthdate", default=None, help="новая дата рождения")

    # stats (★)
    sub.add_parser("stats", help="статистика по студентам")

    args = parser.parse_args()

    try:
        if args.command == "add":
            cmd_add(args)
        elif args.command == "list":
            cmd_list(args)
        elif args.command == "find":
            cmd_find(args)
        elif args.command == "remove":
            cmd_remove(args)
        elif args.command == "update":
            cmd_update(args)
        elif args.command == "stats":
            cmd_stats(args)
    except (ValueError, KeyError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
