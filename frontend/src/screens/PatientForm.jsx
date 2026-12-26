import { useState } from 'react'
import { api } from '../api'

export default function PatientForm({ onStarted }) {
  const [patientCase, setPatientCase] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(e) {
    e.preventDefault()
    if (!patientCase.trim()) return
    setLoading(true)
    setError(null)
    try {
      const { thread_id } = await api.startSession()
      const data = await api.startConsultation(thread_id, patientCase.trim())
      onStarted({ thread_id, ...data })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-8">
      <div className="mb-6">
        <h2 className="text-2xl font-semibold text-slate-800">Nouvelle consultation</h2>
        <p className="text-slate-500 mt-1 text-sm">
          Décrivez le cas clinique du patient. Le système posera 5 questions complémentaires.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1.5">
            Cas initial du patient
          </label>
          <textarea
            value={patientCase}
            onChange={(e) => setPatientCase(e.target.value)}
            rows={5}
            placeholder="Ex : Patient de 35 ans, toux depuis 5 jours, fièvre modérée à 38.2°C, fatigue générale..."
            className="w-full rounded-lg border border-slate-300 px-4 py-3 text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none text-sm"
            disabled={loading}
          />
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg px-4 py-3 text-red-700 text-sm">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading || !patientCase.trim()}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white font-medium py-3 px-6 rounded-lg transition-colors"
        >
          {loading ? 'Démarrage en cours...' : 'Démarrer la consultation'}
        </button>
      </form>
    </div>
  )
}
