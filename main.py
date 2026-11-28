
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI(title="Task Manager API")

DB_PATH = os.getenv("DB_PATH", "tasks.db")


# Database connection
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN DEFAULT 0
            )
        """)


create_table()


# Request model
class Task(BaseModel):
    title: str
    description: str = ""
    completed: bool = False


# Home API
@app.get("/")
def home():
    return {"message": "Welcome to Task Manager API"}


# CREATE task
@app.post("/tasks", status_code=201)
def create_task(task: Task):
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (title, description, completed)
            VALUES (?, ?, ?)
            """,
            (task.title, task.description, task.completed)
        )
        task_id = cursor.lastrowid

    return {"message": "Task created", "id": task_id}


# READ all tasks
@app.get("/tasks")
def get_tasks():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks"
        ).fetchall()

    return [dict(row) for row in rows]


# READ single task
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return dict(row)


# UPDATE task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    with get_db() as conn:
        cursor = conn.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, completed = ?
            WHERE id = ?
            """,
            (task.title, task.description, task.completed, task_id)
        )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task updated"}


# DELETE task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with get_db() as conn:
        cursor = conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task deleted"}
