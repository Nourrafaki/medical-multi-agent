# Multi-Agent Medical Assistant

An academic multi-agent workflow that interviews a patient, writes a preliminary clinical summary, waits for a physician's opinion, then generates a report.

> **Educational project only.** It is not a medical device and does not replace a medical consultation.

## How it works

```mermaid
flowchart LR
    P[Patient case] --> S[Supervisor]
    S --> D[Diagnostic agent<br/>5 questions]
    D --> M[MCP server<br/>red flag lookup]
    D --> S
    S --> H[Physician review<br/>human in the loop]
    H --> S
    S --> R[Report agent]
```

1. The diagnostic agent asks five questions, pausing the LangGraph workflow until each answer arrives.
2. It writes a summary, checks symptoms against a red flag list through an MCP tool, and suggests cautious interim care.
3. The workflow pauses until a physician gives an opinion.
4. The report agent produces the final report, with a disclaimer.

## Tech stack

- **Agents:** LangGraph, LangChain, Groq (`llama-3.3-70b-versatile` by default)
- **Tools:** MCP server over stdio
- **API:** FastAPI
- **Frontend:** React, Vite, Tailwind CSS

## Getting started

You need a [Groq API key](https://console.groq.com).

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env          # then set GROQ_API_KEY
uvicorn app.api:app --port 8000
```

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The interface and the generated texts are in French.

## Limitations

- Sessions are kept in memory and are lost when the API restarts.
- Red flags are matched by simple text search in a small JSON file, and one matching symptom is enough to raise an alert.
- Patient answers are sent to Groq: do not enter real patient data.
- There are no automated tests yet.

## Author

Nour Charif Rafaki, academic project at EMSI Casablanca.
