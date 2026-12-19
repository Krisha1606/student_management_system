
import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [students, setStudents] = useState([])
  const [id, setId] = useState('')
  const [name, setName] = useState('')
  const [course, setCourse] = useState('')
  const [isEdit, setIsEdit] = useState(false)
  const [editId, setEditId] = useState(null)

  const BASE_URL = 'https://student-management-system-uw37.onrender.com'

  console.log(id, name, course)

  async function fetchAllStudents() {
    const response = await axios.get(`${BASE_URL}/students`)
    const result = response.data
    setStudents(result)
  }

  useEffect(() => {
    fetchAllStudents()
  }, [])

  function saveId(event) {
    setId(event.target.value)
  }

  function saveName(event) {
    setName(event.target.value)
  }

  function saveCourse(event) {
    setCourse(event.target.value)
  }

  async function submitform(event) {
    event.preventDefault()

    try {
      if (isEdit) {
        const response = await axios.put(`${BASE_URL}/students/${editId}`, {
          id: Number(id),
          name: name,
          course: course
        })
        window.alert(response.data.detail || response.data.message)
      } else {
        const response = await axios.post(`${BASE_URL}/students`, {
          id: Number(id),
          name: name,
          course: course
        })
        window.alert(response.data.detail || response.data.message)
      }

      setId('')
      setName('')
      setCourse('')
      setIsEdit(false)
      setEditId(null)
      fetchAllStudents()

    } catch (error) {
      window.alert(error.response?.data?.detail || 'Something went wrong')
    }
  }

  function editData(s) {
    setId(s.id)
    setName(s.name)
    setCourse(s.course)
    setIsEdit(true)
    setEditId(s.id)
  }
  async function deleteData(id) {
    const response = await axios.delete(`${BASE_URL}/students/${id}`)
    fetchAllStudents()
    window.alert(response.data.detail)
  }
  return (
    <div className="container">
      <h1>Student Management System</h1>

      <form className="student-form" onSubmit={submitform}>
        <input type="number" placeholder="ID" onChange={saveId} value={id} />
        <input type="text" placeholder="Name" onChange={saveName} value={name} />
        <input type="text" placeholder="Course" onChange={saveCourse} value={course} />

        <button type="submit">{isEdit ? 'Update' : 'Submit'}</button>
      </form>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Course</th>
            <th>Edit</th>
            <th>Delete</th>
          </tr>
        </thead>

        <tbody>
          {students.map((s) => (
            <tr key={s.id}>
              <td>{s.id}</td>
              <td>{s.name}</td>
              <td>{s.course}</td>
              <td>
                <button type="button" className="edit-btn" onClick={() => editData(s)}>
                  Edit
                </button>
              </td>
              <td>
                <button type="button" className="delete-btn" onClick={() => deleteData(s.id)}>
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}


export default App
