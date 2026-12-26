"""Tools liés aux recommandations intermédiaires.

⚠️ NE JAMAIS générer : prescription, posologie, diagnostic définitif.
Recommandations autorisées : repos, hydratation, surveillance, consultation rapide.
"""
import os
import logging
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """Tu es un assistant médical académique (exercice EMSI — Big Data & IA).
Tu produis uniquement des recommandations intermédiaires prudentes à des fins éducatives.
Tu n'émets JAMAIS de diagnostic définitif, prescription, posologie ou ordonnance.
Vocabulaire obligatoire : "recommandation intermédiaire", "orientation clinique préliminaire".
Recommandations autorisées : repos, hydratation, surveillance des symptômes, consultation médicale."""


@tool
def recommend_interim_care(summary: str) -> str:
    """Génère une recommandation intermédiaire prudente à partir de la synthèse clinique.

    Args:
        summary: La synthèse clinique préliminaire.

    Returns:
        Recommandation intermédiaire (str). Ne remplace pas un avis médical.
    """
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0.2,
    )

    prompt = f"""Synthèse clinique préliminaire :
{summary}

Génère une recommandation intermédiaire structurée en 2 parties :
1. Mesures immédiates recommandées (repos, hydratation, surveillance)
2. Critères d'urgence — si ces signes apparaissent, consulter immédiatement

Contraintes absolues :
- Pas de prescription ni de posologie
- Pas de diagnostic définitif
- Terminer par : "Ces recommandations ne remplacent pas une consultation médicale."
- Répondre en français, de façon concise et claire"""

    response = llm.invoke([
        SystemMessage(content=_SYSTEM_PROMPT),
        HumanMessage(content=prompt),
    ])

    result = response.content.strip()
    disclaimer = "Ces recommandations ne remplacent pas une consultation médicale."
    if disclaimer not in result:
        result += f"\n\n{disclaimer}"

    logger.info("recommend_interim_care: recommandation générée")
    return result
