"""PhysicianReview : Human-in-the-Loop pour validation médecin traitant.

Utilise interrupt() de LangGraph pour suspendre le graphe en attendant
la réponse du médecin via l'API.
"""
import logging
from langgraph.types import interrupt
from app.state import MedicalState

logger = logging.getLogger(__name__)


def physician_review_node(state: MedicalState) -> dict:
    """Suspend le graphe et attend la validation du médecin.

    Payload envoyé au médecin : diagnostic_summary + interim_care.
    Valeur de reprise attendue : str (traitement/avis proposé par le médecin).
    """
    logger.info("PhysicianReview: interruption — attente avis médecin")

    physician_input = interrupt({
        "diagnostic_summary": state.get("diagnostic_summary", ""),
        "interim_care": state.get("interim_care", ""),
    })

    logger.info("PhysicianReview: avis médecin reçu")

    return {
        "physician_treatment": physician_input,
        "next": "report_agent",
    }
