const BASE = '/api'

async function request(method, path, body) {
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Erreur serveur')
  }
  return res.json()
}

export const api = {
  startSession: () => request('POST', '/sessions/start'),
  startConsultation: (thread_id, patient_initial_case) =>
    request('POST', '/consultation/start', { thread_id, patient_initial_case }),
  resume: (thread_id, answer) =>
    request('POST', '/consultation/resume', { thread_id, answer }),
  getState: (thread_id) => request('GET', `/consultation/${thread_id}`),
  getReport: (thread_id) => request('GET', `/consultation/${thread_id}/report`),
}
