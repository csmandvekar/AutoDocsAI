import { useParams } from 'react-router-dom'
import { useState } from 'react'
import axios from 'axios'
import { useAuth } from '../context/AuthContext'

export default function RepoDetail() {
  const { id } = useParams()
  const { session } = useAuth()
  const [analyzing, setAnalyzing] = useState(false)
  const [report, setReport] = useState('')

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

  const handleAnalyze = async () => {
    setAnalyzing(true)
    try {
      const res = await axios.post(`${API_URL}/repos/${id}/analyze`, {}, {
        headers: { Authorization: `Bearer ${session?.access_token}` }
      })
      setReport(res.data.report)
    } catch (err) {
      console.error(err)
    } finally {
      setAnalyzing(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-4">Repository Analysis</h1>
        <button 
          onClick={handleAnalyze}
          disabled={analyzing}
          className="bg-green-600 hover:bg-green-500 px-6 py-2 rounded mb-8 disabled:opacity-50"
        >
          {analyzing ? 'Analyzing...' : 'Run Analysis'}
        </button>
        
        {report && (
          <div className="bg-gray-800 p-6 rounded-lg prose prose-invert max-w-none">
            <pre className="whitespace-pre-wrap font-sans">{report}</pre>
          </div>
        )}
      </div>
    </div>
  )
}
