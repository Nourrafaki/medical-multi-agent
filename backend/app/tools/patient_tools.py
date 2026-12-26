import logging
from langgraph.types import interrupt

logger = logging.getLogger(__name__)


def ask_patient(question: str, question_number: int) -> str:
    """Pose une question au patient via interrupt LangGraph et retourne sa réponse."""
    logger.info("ask_patient: attente réponse question %d", question_number)
    answer = interrupt({"question": question, "question_number": question_number})
    logger.info("ask_patient: réponse reçue pour question %d", question_number)
    return answer
