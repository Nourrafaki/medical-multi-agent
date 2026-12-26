import { useState } from 'react'
import { api } from '../api'

export default function QuestionAnswer({ session, onAnswered }) {
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const questionNumber = session?.interrupt?.question_number ?? 1
  const question = session?.interrupt?.question ?? ''

  async function handleSubmit(e) {
    e.preventDefault()
    if (!answer.trim()) return
    setLoading(true)
    setError(null)
    try {
      const data = await api.resume(session.thread_id, answer.trim())
      setAnswer('')
      onAnswered({ thread_id: session.thread_id, ...data })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
        <div className="flex items-center gap-3 mb-4">
          <span className="bg-blue-100 text-blue-700 text-xs font-semibold px-3 py-1 rounded-full">
            Question {questionNumber} / 5
          </span>
          <div className="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden">
            <div
              className="h-full bg-blue-500 rounded-full transition-all duration-300"
              style={{ width: `${(questionNumber / 5) * 100}%` }}
            />
          </div>
        </div>

        <div className="bg-blue-50 border border-blue-100 rounded-xl p-4 mb-5">
          <p className="text-slate-700 font-medium leading-relaxed">{question}</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">
              Réponse du patient
            </label>
            <textarea
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              rows={3}
              placeholder="Saisissez la réponse du patient..."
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
            disabled={loading || !answer.trim()}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white font-medium py-3 px-6 rounded-lg transition-colors"
          >
            {loading ? 'Envoi en cours...' : 'Envoyer la réponse'}
          </button>
        </form>
      </div>

      <p className="text-center text-xs text-slate-400">
        Thread ID : {session?.thread_id}
      </p>
    </div>
  )
}
