from models import init_db, Task, Status
from services import filter_tasks, save_task

STATUS_OPTIONS = [Status.TODO, Status.IN_PROGRESS, Status.DONE]


def choose_status(prompt="Выберите статус:", allow_none=False):
    print(prompt)
    for i, st in enumerate(STATUS_OPTIONS, start=1):
        print(f"  {i}. {st.value}")
    if allow_none:
        print("  0. Все статусы (без фильтра)")

    while True:
        raw = input("Введите номер: ").strip()

        if allow_none and raw == "0":
            return None

        if raw.isdigit() and 1 <= int(raw) <= len(STATUS_OPTIONS):
            return STATUS_OPTIONS[int(raw) - 1]

        for st in STATUS_OPTIONS:
            if raw.lower() == st.value.lower():
                return st

        allowed = "0-3" if allow_none else "1-3"
        print(f"Некорректный ввод. Введите {allowed} или точное название статуса.")


def row_to_task(row):
    return Task(
        id=row[0],
        title=row[1],
        description=row[2],
        status=Status(row[3]),
        assignee_id=row[4],
    )


def print_tasks(rows):
    if not rows:
        print("Задач нет")
        return
    for row in rows:
        t = row_to_task(row)
        print(f"{t.id}. [{t.status.value}] {t.title} | исполнитель={t.assignee_id}")


def main():
    conn = init_db()
    print("TaskManager запущен.")
    print("Команды: add, list, filter, status, delete, exit")

    while True:
        cmd = input("> ").strip().lower()

        if cmd in {"exit", "quit"}:
            break

        elif cmd == "add":
            title = input("Title: ")
            desc = input("Description: ")
            assignee = input("Assignee ID (число или пусто): ").strip()
            assignee_id = int(assignee) if assignee.isdigit() else None

            try:
                task = Task.create(title, desc, assignee_id)
                save_task(conn, task)
                print(f"Задача создана: ID={task.id}, статус={task.status.value}")
            except ValueError as e:
                print(f"Ошибка: {e}")

        elif cmd == "list":
            rows = conn.execute(
                "SELECT id, title, description, status, assignee_id FROM tasks"
            ).fetchall()
            print_tasks(rows)

        elif cmd == "filter":
            status = choose_status("Фильтр по статусу:", allow_none=True)

            rows = conn.execute(
                "SELECT id, title, description, status, assignee_id FROM tasks"
            ).fetchall()
            tasks = [row_to_task(r) for r in rows]
            filtered = filter_tasks(tasks, status=status)

            if not filtered:
                print("Ничего не найдено")
            else:
                for t in filtered:
                    print(f"{t.id}. [{t.status.value}] {t.title} | исполнитель={t.assignee_id}")

        elif cmd == "status":
            rows = conn.execute("SELECT id, title, status FROM tasks").fetchall()

            if not rows:
                print("Задач нет")
                continue

            print("Список задач:")
            for row in rows:
                print(f"{row[0]}. [{row[2]}] {row[1]}")

            raw_id = input("ID задачи для смены статуса: ").strip()
            if not raw_id.isdigit():
                print("Некорректный ID")
                continue

            task_id = int(raw_id)
            if not any(row[0] == task_id for row in rows):
                print("Задача с таким ID не найдена")
                continue

            new_status = choose_status("Новый статус:")
            conn.execute(
                "UPDATE tasks SET status=? WHERE id=?",
                (new_status.value, task_id)
            )
            conn.commit()
            print(f"Статус задачи {task_id} изменён на '{new_status.value}'")

        elif cmd == "delete":
            rows = conn.execute("SELECT id, title, status FROM tasks").fetchall()

            if not rows:
                print("Задач нет — удалять нечего")
                continue

            print("Список задач:")
            for row in rows:
                print(f"{row[0]}. [{row[2]}] {row[1]}")

            raw_id = input("ID задачи для удаления: ").strip()
            if not raw_id.isdigit():
                print("Некорректный ID")
                continue

            task_id = int(raw_id)
            task_row = next((r for r in rows if r[0] == task_id), None)
            if task_row is None:
                print("Задача с таким ID не найдена")
                continue

            confirm = input(
                f"Удалить задачу {task_id} «{task_row[1]}»? (y/n): "
            ).strip().lower()
            if confirm not in {"y", "yes", "д", "да"}:
                print("Удаление отменено")
                continue

            conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
            conn.commit()
            print(f"Задача {task_id} удалена")

        else:
            print("Неизвестная команда. Доступно: add, list, filter, status, delete, exit")

    conn.close()


if __name__ == "__main__":
    main()