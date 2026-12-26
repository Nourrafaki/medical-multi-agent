import logging
import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from app.state import MedicalState
from app.tools.patient_tools import ask_patient
from app.tools.care_tools import recommend_interim_care
from app.tools.mcp_client import get_mcp_tools

logger = logging.getLogger(__name__)

MAX_QUESTIONS = 5

_SYSTEM_PROMPT = """Tu es un assistant médical académique (exercice EMSI — Big Data & IA).
Tu produis des synthèses cliniques préliminaires à des fins éducatives uniquement.
Tu n'émets JAMAIS de diagnostic définitif ni de prescription.
Vocabulaire obligatoire : "orientation clinique préliminaire", "synthèse clinique", "recommandation intermédiaire".
Interdit : "diagnostic", "prescription", "ordonnance"."""


def _generate_question(llm, patient_case: str, patient_answers: list, question_number: int) -> str:
    previous_qa = "\n".join(
        f"Q{i + 1}: {qa['question']}\nR{i + 1}: {qa['answer']}"
        for i, qa in enumerate(patient_answers)
    )

    prompt = f"""Cas patient : {patient_case}

{f"Échanges précédents :\n{previous_qa}\n" if patient_answers else ""}
Pose la question {question_number}/{MAX_QUESTIONS} pour mieux cerner l'état clinique du patient.
La question doit être précise, cliniquement pertinente, et formulée en français.
Réponds avec UNIQUEMENT la question, sans numéro ni introduction."""

    response = llm.invoke([
        SystemMessage(content=_SYSTEM_PROMPT),
        HumanMessage(content=prompt),
    ])
    return response.content.strip()


def _generate_summary(llm, patient_case: str, patient_answers: list) -> str:
    qa_text = "\n".join(
        f"Q{i + 1}: {qa['question']}\nR{i + 1}: {qa['answer']}"
        for i, qa in enumerate(patient_answers)
    )

    prompt = f"""Cas initial : {patient_case}

Échanges avec le patient :
{qa_text}

Produis une synthèse clinique préliminaire structurée en 3 parties :
1. Symptômes principaux identifiés
2. Orientation clinique préliminaire
3. Points de vigilance

Rappel : exercice académique, pas un dispositif médical."""

    response = llm.invoke([
        SystemMessage(content=_SYSTEM_PROMPT),
        HumanMessage(content=prompt),
    ])
    return response.content.strip()


def _build_symptom_phrases(patient_case: str, patient_answers: list) -> list[str]:
    """Extrait les phrases symptomatiques du cas et des réponses pour le MCP."""
    phrases = [patient_case]
    for qa in patient_answers:
        phrases.append(qa.get("answer", ""))
    return phrases


async def diagnostic_agent_node(state: MedicalState) -> dict:
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0.3,
    )

    patient_case = state.get("patient_initial_case", "")
    patient_answers = list(state.get("patient_answers") or [])
    question_count = len(patient_answers)

    # All questions answered — generate summary, check red flags, then interim care
    if question_count >= MAX_QUESTIONS:
        summary = _generate_summary(llm, patient_case, patient_answers)
        logger.info("DiagnosticAgent: synthèse générée après %d questions", MAX_QUESTIONS)

        # MCP: lookup red flags
        red_flags_text = ""
        try:
            symptom_phrases = _build_symptom_phrases(patient_case, patient_answers)
            mcp_tools = await get_mcp_tools()
            lookup_tool = next((t for t in mcp_tools if "red_flag" in t.name), None)
            if lookup_tool:
                alerts = await lookup_tool.ainvoke({"symptoms": symptom_phrases})
                if alerts:
                    red_flags_text = "\n\n⚠️ Signaux d'alerte détectés :\n" + "\n".join(
                        f"- {a['text'] if isinstance(a, dict) else a}" for a in alerts
                    )
                    logger.warning("DiagnosticAgent: red flags détectés : %s", alerts)
        except Exception as exc:
            logger.warning("DiagnosticAgent: MCP lookup_red_flags indisponible : %s", exc)

        full_summary = summary + red_flags_text

        interim = recommend_interim_care.invoke({"summary": full_summary})
        logger.info("DiagnosticAgent: recommandation intermédiaire générée")

        return {
            "diagnostic_summary": full_summary,
            "interim_care": interim,
            "question_count": question_count,
            "next": "physician_review",
        }

    # Generate and ask the next question (one interrupt per node invocation)
    question = _generate_question(llm, patient_case, patient_answers, question_count + 1)
    logger.info("DiagnosticAgent: question %d/%d", question_count + 1, MAX_QUESTIONS)

    answer = ask_patient(question, question_count + 1)

    return {
        "patient_answers": patient_answers + [{"question": question, "answer": answer}],
        "question_count": question_count + 1,
        "next": "diagnostic_agent",
    }
