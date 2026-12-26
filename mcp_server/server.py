"""Serveur MCP exposant le tool lookup_red_flags.

Transport : stdio (compatible LangGraph Studio et tests locaux).
Lancer : python mcp_server/server.py
"""
import json
import logging
from pathlib import Path
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATA_PATH = Path(__file__).parent / "data" / "red_flags.json"

mcp = FastMCP("medical-red-flags")

_red_flags_data: list | None = None


def _load_data() -> list:
    global _red_flags_data
    if _red_flags_data is None:
        with open(DATA_PATH, encoding="utf-8") as f:
            _red_flags_data = json.load(f)["red_flags"]
    return _red_flags_data


@mcp.tool()
def lookup_red_flags(symptoms: list[str]) -> list[str]:
    """Vérifie si des symptômes correspondent à des signaux d'alerte médicaux.

    Args:
        symptoms: Liste de symptômes décrits par le patient.

    Returns:
        Liste des alertes détectées. Vide si aucun signal d'alerte.
    """
    symptoms_lower = [s.lower().strip() for s in symptoms]
    red_flags = _load_data()
    alerts = []

    for entry in red_flags:
        entry_symptoms = [s.lower() for s in entry["symptoms"]]
        # Substring match: entry symptom contained in any input symptom phrase
        if any(es in sym for sym in symptoms_lower for es in entry_symptoms):
            alert = entry["alert"]
            if alert not in alerts:
                alerts.append(alert)

    logger.info("lookup_red_flags: %d symptôme(s) → %d alerte(s)", len(symptoms), len(alerts))
    return alerts


if __name__ == "__main__":
    mcp.run(transport="stdio")
