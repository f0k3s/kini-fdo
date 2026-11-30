import sqlite3
from dataclasses import dataclass
from enum import Enum

class Status(Enum):
    TODO = "To Do"
    IN_PROGRESS = "In Progress"
    DONE = "Done"

@dataclass
class Task:
    id: int | None
    title: str
    description: str
    status: Status
    assignee_id: int | None

    @classmethod
    def create(cls, title: str, description: str, assignee_id: int | None = None):
        if not title or not title.strip():
            raise ValueError("Title is required")
        return cls(None, title.strip(), description, Status.TODO, assignee_id)

def init_db():
    conn = sqlite3.connect("tasks.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL,
            assignee_id INTEGER
        )
    """)
    conn.commit()
    return conn