import pytest
from models import Task, Status
from services import filter_tasks

def test_create_task_success():
    task = Task.create("Подготовить отчёт", "Ежемесячный отчёт", assignee_id=1)
    assert task.title == "Подготовить отчёт"
    assert task.status == Status.TODO

def test_create_task_empty_title():
    with pytest.raises(ValueError):
        Task.create("", "Описание", assignee_id=1)

def test_filter_by_status():
    tasks = [
        Task(1, "A", "desc", Status.TODO, 1),
        Task(2, "B", "desc", Status.DONE, 1),
        Task(3, "C", "desc", Status.TODO, 2),
    ]
    filtered = filter_tasks(tasks, status=Status.TODO)
    assert len(filtered) == 2
    assert all(t.status == Status.TODO for t in filtered)

def test_filter_by_assignee():
    tasks = [
        Task(1, "A", "desc", Status.TODO, 1),
        Task(2, "B", "desc", Status.DONE, 2),
    ]
    filtered = filter_tasks(tasks, assignee_id=2)
    assert len(filtered) == 1
    assert filtered[0].assignee_id == 2

def test_filter_empty_result():
    tasks = [Task(1, "A", "desc", Status.TODO, 1)]
    filtered = filter_tasks(tasks, status=Status.DONE)
    assert filtered == []