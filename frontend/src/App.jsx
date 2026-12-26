import { useState } from 'react'
import PatientForm from './screens/PatientForm'
import QuestionAnswer from './screens/QuestionAnswer'
import PhysicianReview from './screens/PhysicianReview'
import FinalReport from './screens/FinalReport'

const SCREENS = { INTAKE: 'intake', QA: 'qa', PHYSICIAN: 'physician', REPORT: 'report' }

export default function App() {
  const [screen, setScreen] = useState(SCREENS.INTAKE)
  const [session, setSession] = useState(null)

  function handleConsultationStarted(data) {
    setSession(data)
    setScreen(SCREENS.QA)
  }

  function handleQuestionAnswered(data) {
    setSession(data)
    if (!data.interrupt) {
      setScreen(SCREENS.PHYSICIAN)
    }
  }

  function handlePhysicianSubmitted(data) {
    setSession(data)
    setScreen(SCREENS.REPORT)
  }

  function handleRestart() {
    setSession(null)
    setScreen(SCREENS.INTAKE)
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <header className="bg-blue-700 text-white px-6 py-4 shadow-md">
        <div className="max-w-3xl mx-auto">
          <h1 className="text-xl font-semibold tracking-tight">
            Système d'orientation clinique — EMSI Big Data &amp; IA
          </h1>
          <p className="text-blue-200 text-sm mt-0.5">
            Exercice académique · Ne remplace pas une consultation médicale
          </p>
        </div>
      </header>

      <main className="flex-1 py-8 px-4">
        <div className="max-w-3xl mx-auto">
          {screen === SCREENS.INTAKE && (
            <PatientForm onStarted={handleConsultationStarted} />
          )}
          {screen === SCREENS.QA && (
            <QuestionAnswer session={session} onAnswered={handleQuestionAnswered} />
          )}
          {screen === SCREENS.PHYSICIAN && (
            <PhysicianReview session={session} onSubmitted={handlePhysicianSubmitted} />
          )}
          {screen === SCREENS.REPORT && (
            <FinalReport session={session} onRestart={handleRestart} />
          )}
        </div>
      </main>

      <footer className="bg-amber-50 border-t border-amber-200 py-3 px-6 text-center text-sm text-amber-800">
        ⚠️ Ce système ne remplace pas une consultation médicale. Exercice académique uniquement.
      </footer>
    </div>
  )
}
