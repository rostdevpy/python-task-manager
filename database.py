import sqlite3
from pathlib import Path
from typing import Optional


DB_PATH = Path(__file__).resolve().parent / "tasks.db"


def get_connection() -> sqlite3.Connection:
    """Создаёт соединение с базой данных."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_table() -> None:
    """Создаёт таблицу задач и обновляет старую структуру базы."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Средний',
                deadline TEXT,
                is_completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        existing_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(tasks)").fetchall()
        }

        columns_to_add = {
            "description": "TEXT NOT NULL DEFAULT ''",
            "priority": "TEXT NOT NULL DEFAULT 'Средний'",
            "deadline": "TEXT",
            "created_at": "TEXT",
        }

        for column_name, column_type in columns_to_add.items():
            if column_name not in existing_columns:
                connection.execute(
                    f"ALTER TABLE tasks ADD COLUMN {column_name} {column_type}"
                )

        connection.execute(
            """
            UPDATE tasks
            SET created_at = CURRENT_TIMESTAMP
            WHERE created_at IS NULL
            """
        )


def add_task(
    title: str,
    description: str = "",
    priority: str = "Средний",
    deadline: Optional[str] = None,
) -> int:
    """Добавляет задачу и возвращает её ID."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO tasks (title, description, priority, deadline)
            VALUES (?, ?, ?, ?)
            """,
            (title, description, priority, deadline),
        )
        return int(cursor.lastrowid)


def get_tasks(
    status: Optional[str] = None,
    search_text: Optional[str] = None,
) -> list[sqlite3.Row]:
    """Возвращает список задач с фильтрацией и поиском."""
    query = """
        SELECT
            id,
            title,
            description,
            priority,
            deadline,
            is_completed,
            created_at
        FROM tasks
        WHERE 1 = 1
    """
    parameters: list[object] = []

    if status == "completed":
        query += " AND is_completed = 1"
    elif status == "active":
        query += " AND is_completed = 0"

    if search_text:
        query += """
            AND (
                title LIKE ?
                OR description LIKE ?
            )
        """
        pattern = f"%{search_text}%"
        parameters.extend([pattern, pattern])

    query += """
        ORDER BY
            is_completed ASC,
            CASE priority
                WHEN 'Высокий' THEN 1
                WHEN 'Средний' THEN 2
                WHEN 'Низкий' THEN 3
                ELSE 4
            END,
            deadline IS NULL,
            deadline,
            id DESC
    """

    with get_connection() as connection:
        return connection.execute(query, parameters).fetchall()


def get_task(task_id: int) -> Optional[sqlite3.Row]:
    """Возвращает одну задачу по ID."""
    with get_connection() as connection:
        return connection.execute(
            """
            SELECT
                id,
                title,
                description,
                priority,
                deadline,
                is_completed,
                created_at
            FROM tasks
            WHERE id = ?
            """,
            (task_id,),
        ).fetchone()


def complete_task(task_id: int) -> bool:
    """Отмечает задачу выполненной."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET is_completed = 1
            WHERE id = ?
            """,
            (task_id,),
        )
        return cursor.rowcount > 0


def restore_task(task_id: int) -> bool:
    """Возвращает задачу в список активных."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET is_completed = 0
            WHERE id = ?
            """,
            (task_id,),
        )
        return cursor.rowcount > 0


def update_task(
    task_id: int,
    title: str,
    description: str,
    priority: str,
    deadline: Optional[str],
) -> bool:
    """Изменяет существующую задачу."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET
                title = ?,
                description = ?,
                priority = ?,
                deadline = ?
            WHERE id = ?
            """,
            (title, description, priority, deadline, task_id),
        )
        return cursor.rowcount > 0


def delete_task(task_id: int) -> bool:
    """Удаляет задачу."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM tasks
            WHERE id = ?
            """,
            (task_id,),
        )
        return cursor.rowcount > 0


def clear_completed_tasks() -> int:
    """Удаляет все выполненные задачи."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM tasks
            WHERE is_completed = 1
            """
        )
        return cursor.rowcount


def get_statistics() -> dict[str, int]:
    """Возвращает статистику по задачам."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN is_completed = 0 THEN 1 ELSE 0 END) AS active,
                SUM(CASE WHEN is_completed = 1 THEN 1 ELSE 0 END) AS completed
            FROM tasks
            """
        ).fetchone()

    return {
        "total": row["total"] or 0,
        "active": row["active"] or 0,
        "completed": row["completed"] or 0,
    }