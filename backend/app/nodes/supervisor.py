import logging
from app.state import MedicalState

logger = logging.getLogger(__name__)


def supervisor_node(state: MedicalState) -> dict:
    next_step = state.get("next", "diagnostic_agent")
    logger.info("Supervisor: routing vers %s", next_step)
    return {}
