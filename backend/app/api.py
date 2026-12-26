"""
API FastAPI exposant le graphe médical.

Endpoints :
    POST /sessions/start
    POST /consultation/start
    POST /consultation/resume
    GET  /consultation/{thread_id}
    GET  /consultation/{thread_id}/report
"""
import uuid
import logging
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langgraph.types import Command
from app.graph import graph

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Medical Diagnostic Multi-Agent API",
    description="API académique. Ne remplace pas une consultation médicale.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Schemas ────────────────────────────────────────────────────────────────────

class StartConsultationRequest(BaseModel):
    thread_id: str
    patient_initial_case: str


class ResumeConsultationRequest(BaseModel):
    thread_id: str
    answer: str


# ── Helpers ────────────────────────────────────────────────────────────────────

def _config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def _extract_interrupt_payload(state) -> dict | None:
    """Retourne le payload interrupt actif s'il existe, sinon None."""
    tasks = getattr(state, "tasks", None) or []
    for task in tasks:
        interrupts = getattr(task, "interrupts", None) or []
        if interrupts:
            return interrupts[0].value
    return None


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "name": "Medical Diagnostic API",
        "status": "OK",
        "disclaimer": "Ce système ne remplace pas une consultation médicale.",
    }


@app.post("/sessions/start")
def start_session():
    """Crée un nouveau thread_id pour une consultation."""
    thread_id = str(uuid.uuid4())
    logger.info("Nouvelle session créée : %s", thread_id)
    return {"thread_id": thread_id}


@app.post("/consultation/start")
async def start_consultation(body: StartConsultationRequest):
    """Lance le graphe avec le cas initial patient.

    Le graphe tourne jusqu'au premier interrupt (question patient).
    """
    config = _config(body.thread_id)
    initial_state = {
        "patient_initial_case": body.patient_initial_case,
        "patient_answers": [],
        "question_count": 0,
    }

    async for _ in graph.astream(initial_state, config=config, stream_mode="values"):
        pass

    state = await graph.aget_state(config)
    interrupt_payload = _extract_interrupt_payload(state)

    return {
        "thread_id": body.thread_id,
        "status": "waiting_patient" if interrupt_payload else "running",
        "interrupt": interrupt_payload,
    }


@app.post("/consultation/resume")
async def resume_consultation(body: ResumeConsultationRequest):
    """Reprend le graphe après un interrupt (réponse patient ou médecin).

    Passe `answer` comme valeur de reprise à interrupt().
    """
    config = _config(body.thread_id)

    try:
        async for _ in graph.astream(Command(resume=body.answer), config=config, stream_mode="values"):
            pass
    except Exception as exc:
        logger.error("Erreur lors du resume : %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))

    state = await graph.aget_state(config)
    interrupt_payload = _extract_interrupt_payload(state)

    current_values = state.values if hasattr(state, "values") else {}
    is_finished = not state.next

    return {
        "thread_id": body.thread_id,
        "status": "finished" if is_finished else "waiting",
        "interrupt": interrupt_payload,
        "state": {
            "question_count": current_values.get("question_count", 0),
            "diagnostic_summary": current_values.get("diagnostic_summary"),
            "interim_care": current_values.get("interim_care"),
            "physician_treatment": current_values.get("physician_treatment"),
            "final_report": current_values.get("final_report"),
        },
    }


@app.get("/consultation/{thread_id}")
async def get_consultation(thread_id: str):
    """Retourne l'état courant de la consultation."""
    state = await graph.aget_state(_config(thread_id))
    if state is None:
        raise HTTPException(status_code=404, detail="Session introuvable")

    values = state.values if hasattr(state, "values") else {}
    interrupt_payload = _extract_interrupt_payload(state)

    return {
        "thread_id": thread_id,
        "status": "waiting" if interrupt_payload else ("finished" if not state.next else "running"),
        "interrupt": interrupt_payload,
        "state": {
            "question_count": values.get("question_count", 0),
            "diagnostic_summary": values.get("diagnostic_summary"),
            "interim_care": values.get("interim_care"),
            "physician_treatment": values.get("physician_treatment"),
            "final_report": values.get("final_report"),
        },
    }


@app.get("/consultation/{thread_id}/report")
async def get_report(thread_id: str):
    """Retourne le rapport final structuré."""
    state = await graph.aget_state(_config(thread_id))
    if state is None:
        raise HTTPException(status_code=404, detail="Session introuvable")

    values = state.values if hasattr(state, "values") else {}
    report = values.get("final_report")

    if not report:
        raise HTTPException(status_code=404, detail="Rapport pas encore disponible.")

    return {
        "thread_id": thread_id,
        "report": report,
        "disclaimer": "Ce système ne remplace pas une consultation médicale.",
    }
