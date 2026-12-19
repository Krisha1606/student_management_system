from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()

class Student(BaseModel):
    id:int = None
    name:str = None
    course:str = None

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
connection = psycopg2.connect(os.getenv("DATABASE_URL"))
# connection = psycopg2.connect(
#     host='localhost',
#     port='5432',
#     database='postgres',
#     user='postgres',
#     password='Vaghani123@@'
# )

# Get All Students
@app.get('/students')
def get_all_students():
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students')
    rows = cursor.fetchall()
    print(rows)
    result = []
    for row in rows:
        result.append({
            'id': row[0],
            'name': row[1],
            'course': row[2]
        })
    cursor.close()
    return result


@app.get('/students/{id}')
def get_single_student(id: int):
    try:
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id = %s', (id,))
        row = cursor.fetchone()
        cursor.close()
        return {
            'id': row[0],
            'name': row[1],
            'course': row[2]
        }
    except:
        raise HTTPException(status_code=404, detail="ID not found")

# Create Student Record
@app.post('/students')
def create_student_record(student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO students (id, name,course) VALUES (%s, %s, %s)', (student.id, student.name, student.course))
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=201, detail="Student record created successfully")
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail="Student with this ID already exists")

# Update Student Record
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE students SET id = %s, name = %s, course = %s WHERE id = %s', (student.id, student.name, student.course, id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404, detail="ID not found")
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail="Student record updated successfully")
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400, detail="Student with this ID already exists")

# partial updates
@app.patch('/students/{id}')
def partial_update_student(id: int, student: Student):
    try:
        cursor = connection.cursor()
        if(student.id != None):
            cursor.execute('UPDATE students SET id = %s WHERE id = %s', (student.id, id))
        if(student.name != None):
            cursor.execute('UPDATE students SET name = %s WHERE id = %s', (student.name, id))
        if(student.course != None):
            cursor.execute('UPDATE students SET course = %s WHERE id = %s', (student.course, id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404, detail="ID not found")
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail="Student record partially updated successfully")
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400, detail="Student with this ID already exists")

# Delete Student Record
@app.delete('/students/{id}')
def delete_student_record(id: int):
    cursor = connection.cursor()
    cursor.execute('DELETE FROM students WHERE id = %s', (id,))
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=404, detail="ID not found")
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200, detail="Student record deleted successfully")