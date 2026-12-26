import { useEffect, useState } from 'react'
import { api } from '../api'

export default function FinalReport({ session, onRestart }) {
  const [report, setReport] = useState(session?.state?.final_report ?? '')
  const [loading, setLoading] = useState(!report)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (report) return
    api.getReport(session.thread_id)
      .then((data) => setReport(data.report))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
        <div className="flex items-center justify-between mb-5">
          <h2 className="text-lg font-semibold text-slate-800">Rapport final</h2>
          <span className="bg-green-100 text-green-700 text-xs font-semibold px-3 py-1 rounded-full">
            Consultation terminée
          </span>
        </div>

        {loading && (
          <div className="flex items-center justify-center py-12 text-slate-400 text-sm">
            Chargement du rapport...
          </div>
        )}

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg px-4 py-3 text-red-700 text-sm">
            {error}
          </div>
        )}

        {report && (
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-5 text-sm text-slate-700 leading-relaxed whitespace-pre-wrap font-mono">
            {report}
          </div>
        )}

        <div className="mt-5 bg-amber-50 border border-amber-300 rounded-xl px-4 py-3 text-amber-800 text-sm font-medium text-center">
          ⚠️ Ce système ne remplace pas une consultation médicale. Exercice académique uniquement.
        </div>
      </div>

      <div className="flex gap-3">
        <button
          onClick={onRestart}
          className="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-medium py-3 px-6 rounded-lg transition-colors"
        >
          Nouvelle consultation
        </button>
        {report && (
          <button
            onClick={() => {
              const blob = new Blob([report], { type: 'text/plain;charset=utf-8' })
              const url = URL.createObjectURL(blob)
              const a = document.createElement('a')
              a.href = url
              a.download = `rapport_${session.thread_id.slice(0, 8)}.txt`
              a.click()
              URL.revokeObjectURL(url)
            }}
            className="flex-1 bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium py-3 px-6 rounded-lg transition-colors"
          >
            Télécharger le rapport
          </button>
        )}
      </div>

      <p className="text-center text-xs text-slate-400">Thread ID : {session?.thread_id}</p>
    </div>
  )
}
