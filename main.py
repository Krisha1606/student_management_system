from contextlib import contextmanager
import os

import psycopg2
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

load_dotenv()


class Student(BaseModel):
    id: int | None = None
    name: str | None = None
    course: str | None = None


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@contextmanager
def get_db_connection():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise HTTPException(
            status_code=500,
            detail="DATABASE_URL environment variable is not set",
        )
    conn = None
    try:
        conn = psycopg2.connect(database_url.strip())
        yield conn
    except psycopg2.IntegrityError:
        if conn is not None:
            conn.rollback()
        raise
    except psycopg2.Error as exc:
        if conn is not None:
            conn.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {exc}",
        ) from exc
    finally:
        if conn is not None:
            conn.close()


@app.get("/")
def root():
    return {"status": "ok", "message": "Student Management System API is running"}


@app.get("/health")
def health_check():
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
    return {"status": "ok", "database": "connected"}


# Get All Students
@app.get("/students")
def get_all_students():
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, name, course FROM students ORDER BY id")
            rows = cursor.fetchall()
    return [
        {"id": row[0], "name": row[1], "course": row[2]}
        for row in rows
    ]


@app.get("/students/{id}")
def get_single_student(id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, name, course FROM students WHERE id = %s",
                (id,),
            )
            row = cursor.fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="ID not found")
    return {"id": row[0], "name": row[1], "course": row[2]}


# Create Student Record
@app.post("/students", status_code=201)
def create_student_record(student: Student):
    if student.id is None or not student.name or not student.course:
        raise HTTPException(
            status_code=400,
            detail="id, name, and course are required",
        )
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO students (id, name, course) VALUES (%s, %s, %s)",
                    (student.id, student.name, student.course),
                )
            conn.commit()
    except psycopg2.IntegrityError as exc:
        raise HTTPException(
            status_code=400,
            detail="Student with this ID already exists",
        ) from exc
    return JSONResponse(
        status_code=201,
        content={"detail": "Student record created successfully"},
    )


# Update Student Record
@app.put("/students/{id}")
def update_student_record(id: int, student: Student):
    if student.id is None or not student.name or not student.course:
        raise HTTPException(
            status_code=400,
            detail="id, name, and course are required",
        )
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE students SET id = %s, name = %s, course = %s WHERE id = %s",
                    (student.id, student.name, student.course, id),
                )
                if cursor.rowcount == 0:
                    raise HTTPException(status_code=404, detail="ID not found")
            conn.commit()
    except psycopg2.IntegrityError as exc:
        raise HTTPException(
            status_code=400,
            detail="Student with this ID already exists",
        ) from exc
    return {"detail": "Student record updated successfully"}


# Partial Update Student Record
@app.patch("/students/{id}")
def partial_update_student(id: int, student: Student):
    updates = []
    values = []
    if student.id is not None:
        updates.append("id = %s")
        values.append(student.id)
    if student.name is not None:
        updates.append("name = %s")
        values.append(student.name)
    if student.course is not None:
        updates.append("course = %s")
        values.append(student.course)
    if not updates:
        raise HTTPException(
            status_code=400,
            detail="At least one field must be provided for update",
        )
    values.append(id)
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"UPDATE students SET {', '.join(updates)} WHERE id = %s",
                    tuple(values),
                )
                if cursor.rowcount == 0:
                    raise HTTPException(status_code=404, detail="ID not found")
            conn.commit()
    except psycopg2.IntegrityError as exc:
        raise HTTPException(
            status_code=400,
            detail="Student with this ID already exists",
        ) from exc
    return {"detail": "Student record partially updated successfully"}


# Delete Student Record
@app.delete("/students/{id}")
def delete_student_record(id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM students WHERE id = %s", (id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="ID not found")
        conn.commit()
    return {"detail": "Student record deleted successfully"}
