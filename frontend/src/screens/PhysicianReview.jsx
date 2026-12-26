import { useState } from 'react'
import { api } from '../api'

export default function PhysicianReview({ session, onSubmitted }) {
  const [treatment, setTreatment] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const diagnosticSummary = session?.interrupt?.diagnostic_summary ?? session?.state?.diagnostic_summary ?? ''
  const interimCare = session?.interrupt?.interim_care ?? session?.state?.interim_care ?? ''

  async function handleSubmit(e) {
    e.preventDefault()
    if (!treatment.trim()) return
    setLoading(true)
    setError(null)
    try {
      const data = await api.resume(session.thread_id, treatment.trim())
      onSubmitted({ thread_id: session.thread_id, ...data })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
        <div className="flex items-center gap-2 mb-5">
          <span className="w-2.5 h-2.5 rounded-full bg-amber-400 animate-pulse" />
          <h2 className="text-lg font-semibold text-slate-800">Revue médecin — en attente de validation</h2>
        </div>

        <div className="space-y-4 mb-6">
          <div>
            <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide mb-2">
              Synthèse clinique préliminaire
            </h3>
            <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-sm text-slate-700 leading-relaxed whitespace-pre-wrap max-h-52 overflow-y-auto">
              {diagnosticSummary || '—'}
            </div>
          </div>

          <div>
            <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide mb-2">
              Recommandations intermédiaires
            </h3>
            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-sm text-slate-700 leading-relaxed whitespace-pre-wrap max-h-44 overflow-y-auto">
              {interimCare || '—'}
            </div>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">
              Avis et traitement proposé par le médecin
            </label>
            <textarea
              value={treatment}
              onChange={(e) => setTreatment(e.target.value)}
              rows={4}
              placeholder="Saisissez l'avis clinique et les recommandations de traitement du médecin..."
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
            disabled={loading || !treatment.trim()}
            className="w-full bg-green-600 hover:bg-green-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white font-medium py-3 px-6 rounded-lg transition-colors"
          >
            {loading ? 'Génération du rapport...' : 'Valider et générer le rapport final'}
          </button>
        </form>
      </div>

      <p className="text-center text-xs text-slate-400">Thread ID : {session?.thread_id}</p>
    </div>
  )
}
