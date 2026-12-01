# todo.py
"""
Простой менеджер задач (todo-лист).

Содержит класс TaskManager, который хранит задачи в памяти
и предоставляет методы добавления, завершения и фильтрации.

Пример использования:
    tm = TaskManager()
    tm.add_task("Купить хлеб", priority="high")
    tm.complete_task(1)
    print(tm.filter_tasks(done=False))
"""

from itertools import count
from typing import Literal, Optional

# Допустимые значения приоритета
Priority = Literal["low", "medium", "high"]
_VALID_PRIORITIES = {"low", "medium", "high"}


class TaskManager:
    """Хранилище задач и операции над ними."""

    def __init__(self) -> None:
        # dict вместо list: O(1) поиск по id и стабильные ключи
        self._tasks: dict[int, dict] = {}
        # счётчик ID не зависит от количества задач — не ломается при удалении
        self._ids = count(1)

    def add_task(self, title: str, priority: Priority = "medium") -> dict:
        """
        Добавить задачу.

        :param title: текст задачи (непустой)
        :param priority: "low" | "medium" | "high"
        :return: копия созданной задачи
        :raises TypeError: если title не строка
        :raises ValueError: если title пустой или priority недопустим
        """
        if not isinstance(title, str):
            raise TypeError("title должен быть строкой")

        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Название не может быть пустым")

        if priority not in _VALID_PRIORITIES:
            raise ValueError(f"Недопустимый приоритет: {priority!r}")

        task_id = next(self._ids)
        task = {
            "id": task_id,
            "title": clean_title,
            "priority": priority,
            "done": False,
        }
        self._tasks[task_id] = task
        return task.copy()  # наружу отдаём копию

    def complete_task(self, task_id: int) -> bool:
        """
        Отметить задачу выполненной.

        :return: True, если задача найдена и ещё не была выполнена,
                 иначе False (нет такой задачи или уже выполнена)
        """
        task = self._tasks.get(task_id)
        if task is None or task["done"]:
            return False
        task["done"] = True
        return True

    def filter_tasks(
        self,
        priority: Optional[Priority] = None,
        done: Optional[bool] = None,
    ) -> list[dict]:
        """
        Вернуть список задач, подходящих под фильтры.

        :param priority: если задан — только с этим приоритетом
        :param done: если задан — только выполненные (True) или невыполненные (False)
        :return: список копий задач
        """
        return [
            t.copy()
            for t in self._tasks.values()
            if (priority is None or t["priority"] == priority)
            and (done is None or t["done"] == done)
        ]


# --- Демонстрация работы (запускается только при прямом запуске файла) ---
if __name__ == "__main__":
    tm = TaskManager()
    
    while True:
        print("\n--- МЕНЕДЖЕР ЗАДАЧ ---")
        print("1. Добавить задачу")
        print("2. Показать все задачи")
        print("3. Отметить задачу выполненной")
        print("4. Выход")
        
        choice = input("Выберите действие (1-4): ")
        
        if choice == "1":
            title = input("Введите название задачи: ")
            priority = input("Приоритет (low/medium/high): ")
            try:
                tm.add_task(title, priority=priority)
                print("✅ Задача добавлена!")
            except Exception as e:
                print(f"❌ Ошибка: {e}")
                
        elif choice == "2":
            print("\nСписок задач:")
            tasks = tm.filter_tasks()
            if not tasks:
                print("Список пуст.")
            for t in tasks:
                status = "[x]" if t["done"] else "[ ]"
                print(f"{status} ID: {t['id']} | {t['title']} ({t['priority']})")
                
        elif choice == "3":
            try:
                task_id = int(input("Введите ID задачи: "))
                if tm.complete_task(task_id):
                    print("✅ Задача выполнена!")
                else:
                    print("❌ Задача не найдена или уже выполнена.")
            except ValueError:
                print("❌ ID должен быть числом.")
                
        elif choice == "4":
            print("До свидания!")
            break
        else:
            print("❌ Неверный ввод.")