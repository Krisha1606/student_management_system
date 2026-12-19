import { useState, useEffect, useCallback } from 'react'
import axios from 'axios'
import './App.css'

const BASE_URL = (
  import.meta.env.VITE_API_URL ||
  'https://student-management-system-uw37.onrender.com'
).replace(/\/$/, '')

function App() {
  const [students, setStudents] = useState([])
  const [id, setId] = useState('')
  const [name, setName] = useState('')
  const [course, setCourse] = useState('')
  const [isEdit, setIsEdit] = useState(false)
  const [editId, setEditId] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchAllStudents = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const response = await axios.get(`${BASE_URL}/students`)
      setStudents(Array.isArray(response.data) ? response.data : [])
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          'Failed to load students. The server may be waking up—please try again.'
      )
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let cancelled = false
    axios
      .get(`${BASE_URL}/students`)
      .then((response) => {
        if (!cancelled) {
          setStudents(Array.isArray(response.data) ? response.data : [])
          setError('')
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err.response?.data?.detail ||
              'Failed to load students. The server may be waking up—please try again.'
          )
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false)
        }
      })
    return () => {
      cancelled = true
    }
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
          name: name.trim(),
          course: course.trim(),
        })
        window.alert(response.data.detail || response.data.message)
      } else {
        const response = await axios.post(`${BASE_URL}/students`, {
          id: Number(id),
          name: name.trim(),
          course: course.trim(),
        })
        window.alert(response.data.detail || response.data.message)
      }

      setId('')
      setName('')
      setCourse('')
      setIsEdit(false)
      setEditId(null)
      await fetchAllStudents()
    } catch (err) {
      window.alert(err.response?.data?.detail || 'Something went wrong')
    }
  }

  function editData(s) {
    setId(s.id)
    setName(s.name)
    setCourse(s.course)
    setIsEdit(true)
    setEditId(s.id)
  }

  async function deleteData(studentId) {
    try {
      const response = await axios.delete(`${BASE_URL}/students/${studentId}`)
      window.alert(response.data.detail)
      await fetchAllStudents()
    } catch (err) {
      window.alert(err.response?.data?.detail || 'Failed to delete student')
    }
  }

  return (
    <div className="container">
      <h1>Student Management System</h1>

      <form className="student-form" onSubmit={submitform}>
        <input type="number" placeholder="ID" onChange={saveId} value={id} required />
        <input type="text" placeholder="Name" onChange={saveName} value={name} required />
        <input type="text" placeholder="Course" onChange={saveCourse} value={course} required />

        <button type="submit">{isEdit ? 'Update' : 'Submit'}</button>
      </form>

      {error && (
        <div className="status-error">
          <p>{error}</p>
          <button type="button" onClick={fetchAllStudents}>
            Retry
          </button>
        </div>
      )}

      {loading && <p className="status-loading">Loading students...</p>}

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
          {!loading && !error && students.length === 0 ? (
            <tr>
              <td colSpan="5">No students found.</td>
            </tr>
          ) : (
            students.map((s) => (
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
            ))
          )}
        </tbody>
      </table>
    </div>
  )
}

export default App
