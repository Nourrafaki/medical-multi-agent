import logging
import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from app.state import MedicalState

logger = logging.getLogger(__name__)

DISCLAIMER = "⚠️ Ce système ne remplace pas une consultation médicale."

_SYSTEM_PROMPT = """Tu génères des rapports cliniques académiques structurés.
Vocabulaire obligatoire : "orientation clinique préliminaire", "synthèse clinique".
Interdit : "diagnostic", "prescription", "ordonnance"."""


def report_agent_node(state: MedicalState) -> dict:
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0.2,
    )

    diagnostic_summary = state.get("diagnostic_summary", "Aucune synthèse disponible.")
    interim_care = state.get("interim_care", "Non renseigné.")
    physician_treatment = state.get("physician_treatment", "Non renseigné.")

    user_prompt = f"""Génère un rapport final structuré à partir des éléments suivants :

Synthèse clinique : {diagnostic_summary}
Recommandations intermédiaires : {interim_care}
Avis médecin : {physician_treatment}

Structure obligatoire du rapport :
1. Résumé du cas
2. Synthèse clinique préliminaire
3. Recommandations intermédiaires
4. Conclusion

Termine le rapport par : "{DISCLAIMER}" """

    response = llm.invoke([
        SystemMessage(content=_SYSTEM_PROMPT),
        HumanMessage(content=user_prompt),
    ])

    final_report = response.content
    if DISCLAIMER not in final_report:
        final_report += f"\n\n{DISCLAIMER}"

    logger.info("ReportAgent: rapport final généré")

    return {
        "final_report": final_report,
        "next": "FINISH",
    }
