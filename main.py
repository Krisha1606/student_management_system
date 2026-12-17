from fastapi import FastAPI
import psycopg2

app = FastAPI()

connection = psycopg2.connect(
    host='localhost',
    port='5432',
    database='postgres',
    user='postgres',
    password='Vaghani123@@'
)
#Get All Students
@app.get('/students')
def get_all_students():
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students')
    rows = cursor.fetchall()
    print(rows)
    result = []
    for row in rows:
        result.append({
            'id':row[0],
            'name':row[1],
            'course':row[2]
        })
    cursor.close()
    return result

@app.get('/students/{id}')
def get_single_student(id: int):
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students WHERE id = %s', (id,))
    row = cursor.fetchone()
    return {
        'id': row[0],
        'name': row[1],
        'course': row[2]
    }
