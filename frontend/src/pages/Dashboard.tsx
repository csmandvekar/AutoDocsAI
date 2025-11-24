import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import axios from 'axios'
import { Plus, Trash2, FileText } from 'lucide-react'
import { Link } from 'react-router-dom'

interface Repo {
  id: string
  repo_url: string
  repo_hash: string
  active: boolean
}

export default function Dashboard() {
  const { session } = useAuth()
  const [repos, setRepos] = useState<Repo[]>([])
  const [newRepoUrl, setNewRepoUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

  const fetchRepos = async () => {
    if (!session) return
    try {
      const res = await axios.get(`${API_URL}/repos/`, {
        headers: { Authorization: `Bearer ${session.access_token}` }
      })
      setRepos(res.data)
    } catch (err) {
      console.error(err)
    }
  }

  useEffect(() => {
    fetchRepos()
  }, [session])

  const handleAddRepo = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newRepoUrl) return
    setLoading(true)
    setError('')
    try {
      await axios.post(`${API_URL}/repos/`, { url: newRepoUrl }, {
        headers: { Authorization: `Bearer ${session?.access_token}` }
      })
      setNewRepoUrl('')
      fetchRepos()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to add repo')
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (id: string) => {
    if (!confirm('Are you sure?')) return
    try {
      await axios.delete(`${API_URL}/repos/${id}`, {
        headers: { Authorization: `Bearer ${session?.access_token}` }
      })
      fetchRepos()
    } catch (err) {
      console.error(err)
    }
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Your Repositories</h1>
        
        <div className="bg-gray-800 p-6 rounded-lg mb-8">
          <form onSubmit={handleAddRepo} className="flex gap-4">
            <input
              type="text"
              value={newRepoUrl}
              onChange={(e) => setNewRepoUrl(e.target.value)}
              placeholder="https://github.com/owner/repo"
              className="flex-1 bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
            />
            <button 
              type="submit" 
              disabled={loading}
              className="bg-blue-600 hover:bg-blue-500 px-6 py-2 rounded flex items-center gap-2 disabled:opacity-50"
            >
              <Plus size={20} />
              {loading ? 'Adding...' : 'Add Repo'}
            </button>
          </form>
          {error && <p className="text-red-400 mt-2">{error}</p>}
        </div>

        <div className="grid gap-4">
          {repos.map(repo => (
            <div key={repo.id} className="bg-gray-800 p-6 rounded-lg flex items-center justify-between">
              <div>
                <h3 className="text-xl font-semibold">{repo.repo_url}</h3>
                <p className="text-gray-400 text-sm">{repo.repo_hash.substring(0, 8)}...</p>
              </div>
              <div className="flex gap-3">
                <Link to={`/repos/${repo.id}`} className="bg-gray-700 hover:bg-gray-600 p-2 rounded text-blue-400">
                  <FileText size={20} />
                </Link>
                <button onClick={() => handleDelete(repo.id)} className="bg-gray-700 hover:bg-gray-600 p-2 rounded text-red-400">
                  <Trash2 size={20} />
                </button>
              </div>
            </div>
          ))}
          {repos.length === 0 && (
            <p className="text-gray-500 text-center py-8">No repositories added yet.</p>
          )}
        </div>
      </div>
    </div>
  )
}
