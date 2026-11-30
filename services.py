from models import Task, Status

def filter_tasks(tasks: list[Task], status: Status | None = None, assignee_id: int | None = None) -> list[Task]:

    result = []
    for task in tasks:
        if status is not None and task.status != status:
            continue
        if assignee_id is not None and task.assignee_id != assignee_id:
            continue
        result.append(task)
    return result

def save_task(conn, task: Task):
    cursor = conn.cursor()
    if task.id is None:
        cursor.execute(
            "INSERT INTO tasks (title, description, status, assignee_id) VALUES (?, ?, ?, ?)",
            (task.title, task.description, task.status.value, task.assignee_id)
        )
        task.id = cursor.lastrowid
    else:
        cursor.execute(
            "UPDATE tasks SET title=?, description=?, status=?, assignee_id=? WHERE id=?",
            (task.title, task.description, task.status.value, task.assignee_id, task.id)
        )
    conn.commit()
    return task