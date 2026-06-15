from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Student Server")

## DB connection

from sqlalchemy import create_engine,text
from langchain_core.tools import tool

engine = create_engine("sqlite:///student.db")

with engine.connect() as conn:
    print("Database connected successfully")

    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER
        )
    """))
    conn.commit()

print("Table created successfully")

from sqlalchemy import text

@mcp.tool()
def add_student(name: str, age: int):
    """
    Add a new student record to the students table.

    Args:
        name (str): Name of the student.
        age (int): Age of the student.

    Returns:
        None
    """
    with engine.connect() as conn:
        conn.execute(
            text("""
                INSERT INTO students (name, age)
                VALUES (:name, :age)
            """),
            {
                "name": name,
                "age": age
            }
        )
        conn.commit()

    print("Record inserted successfully")

@mcp.tool()
def get_student_by_id(student_id: int):
    """
    Retrieve a student record by ID.

    Args:
        student_id (int): Unique ID of the student.

    Returns:
        Row | None:
            Student record if found, otherwise None.
    """
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT * FROM students WHERE id = :id"),
            {"id": student_id}
        )

        student = result.fetchone()

    return student


@mcp.tool()
def get_all_student():
    """
    Fetch all students from the database.

    Use this tool when the user asks to:
    - View all students
    - List all students
    - Show all student records
    - Retrieve the complete student database

    Returns:
        list: All student records from the `students` table.
    """
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT * FROM students")
        )
        students = result.fetchall()

    return students







if __name__ == "__main__":
    mcp.run()