# CopilotKit + AG-UI Dynamic Form Assistant

A demo project exploring **CopilotKit** as a UI layer for AI agents, using the **AG-UI protocol** for real-time bidirectional communication between a React frontend and a Python agent backend.

**The key idea:** The agent defines the form — not the frontend. Say *"I want a passport"* and the agent sends back both the form schema and progressively fills it in as you chat. The same frontend renders a food order, a visa application, or any other form without any code changes.

---

## Architecture

```
┌─────────────────────────┐       ┌──────────────────────────┐       ┌────────────────────────────┐
│  Frontend               │ HTTP  │  Proxy Server            │ HTTP  │  Python Backend            │
│  Vite + React           │──────>│  Express +               │──────>│  FastAPI +                 │
│  @copilotkit/react-*    │  SSE  │  @copilotkit/runtime     │  SSE  │  ag-ui-protocol +          │
│  Port 5173              │<──────│  Port 3001               │<──────│  OpenRouter LLM            │
│                         │       │                          │       │  Port 8000                 │
│  useCoAgent syncs state │       │  Enriches requests with  │       │  Agent decides form schema │
│  DynamicForm renders    │       │  frontend tools/context  │       │  and fills fields via      │
│  whatever agent sends   │       │                          │       │  STATE_SNAPSHOT/STATE_DELTA │
└─────────────────────────┘       └──────────────────────────┘       └────────────────────────────┘
```

### Why three services?
- **Frontend** (Vite/React) — UI only, no backend logic
- **Proxy Server** (Express + `@copilotkit/runtime`) — CopilotKit's Node.js runtime must sit in the middle to enrich requests with registered frontend tools (`useCopilotAction`) and context (`useCopilotReadable`) before forwarding to the agent
- **Backend** (Python FastAPI + AG-UI) — the "deep agent": detects form type, streams replies, emits state events to fill the form

### AG-UI event flow
```
User message → POST /api/copilotkit (proxy) → POST / (Python)
                                                    ↓
                                         RUN_STARTED
                                         STATE_SNAPSHOT  ← sets form schema
                                         TEXT_MESSAGE_CHUNK × N  ← streamed reply
                                         STATE_DELTA  ← fills form fields
                                         RUN_FINISHED
```

---

## Project Structure

```
copilotkit/
├── frontend/                  # Vite + React + TypeScript
│   ├── src/
│   │   ├── App.tsx            # CopilotKit provider + layout
│   │   ├── types/forms.ts     # FormState / FormField interfaces
│   │   └── components/
│   │       ├── DynamicForm.tsx  # Universal form renderer (no hardcoded forms)
│   │       └── ChatPanel.tsx    # CopilotChat wrapper
│   └── package.json
│
├── proxy-server/              # Express + CopilotKit runtime bridge
│   ├── server.ts
│   └── package.json
│
└── backend/                   # Python FastAPI + AG-UI agent
    ├── main.py                # FastAPI app
    ├── agent.py               # Agent logic: form detection, LLM, state events
    ├── form_schemas.py        # Predefined schemas + dummy data
    └── requirements.txt
```

---

## Prerequisites

- Node.js ≥ 18
- Python ≥ 3.11
- An [OpenRouter](https://openrouter.ai) API key (free tier works with `google/gemini-2.0-flash-exp:free`)

---

## Setup & Running

### 1. Python Backend

```bash
cd backend

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and set your OPENROUTER_API_KEY

# Start the agent
uvicorn main:app --port 8000 --reload
```

### 2. Proxy Server

```bash
cd proxy-server
npm install
npm run dev
# Runs on http://localhost:3001
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:5173
```

Open **http://localhost:5173** in your browser.

---

## Demo Walkthrough

| What you say | What happens |
|---|---|
| *"I want to apply for a passport"* | Passport form appears with all fields empty |
| *"My name is John Doe, born 15th March 1990"* | First Name, Last Name, Date of Birth fill in live |
| *"fill with dummy data"* | All remaining fields auto-populate (demo shortcut) |
| *"Actually I need a visa application"* | Form completely replaces with a visa form |
| *"I need a driving licence"* | Switches to driving licence form |
| Edit any field manually | Value is preserved across agent turns |

### Supported form types (predefined)
- **Passport Application** — personal details, address, emergency contact, travel info
- **Visa Application** — passport details, destination, purpose, travel dates
- **Driving Licence** — personal details, licence class, declarations

---

## How It Works

### The Dynamic Form Pattern

The `FormState` object carries both the **schema** (field names, labels, input types) and the **values**. When the agent emits a `STATE_SNAPSHOT` event, the React `useCoAgent` hook receives it and triggers a re-render. `DynamicForm.tsx` maps over `state.fields` and renders whatever the agent sent — no form-specific code on the frontend.

```
Agent sends:
{
  "formType": "passport",
  "formTitle": "Passport Application",
  "fields": [
    { "name": "firstName", "label": "First Name", "type": "text", "value": null, ... },
    { "name": "lastName",  "label": "Last Name",  "type": "text", "value": null, ... },
    ...
  ]
}
          ↓
Frontend receives via useCoAgent → DynamicForm renders the form
          ↓
User chats → Agent extracts values → STATE_DELTA patches → form fills in real-time
```

### Adding a new form type

Only backend changes needed — no frontend changes:

1. Add a new entry to `FORM_SCHEMAS` in `backend/form_schemas.py`
2. Add metadata to `FORM_METADATA`
3. Optionally add dummy data to `DUMMY_DATA`

The same `DynamicForm.tsx` renders it automatically.

---

## Key Technologies

| Technology | Role |
|---|---|
| [CopilotKit](https://docs.copilotkit.ai) | React hooks + UI components for agentic frontends |
| [AG-UI Protocol](https://docs.ag-ui.com) | Standardised SSE event protocol for agent↔UI communication |
| [ag-ui-protocol](https://pypi.org/project/ag-ui-protocol/) | Python SDK for emitting AG-UI events |
| [@copilotkit/runtime](https://www.npmjs.com/package/@copilotkit/runtime) | Node.js runtime that bridges React to AG-UI agents |
| [FastAPI](https://fastapi.tiangolo.com) | Python web framework for the agent endpoint |
| [OpenRouter](https://openrouter.ai) | LLM gateway (supports free-tier models like Gemini Flash) |

---

## Environment Variables

### `backend/.env`
| Variable | Default | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | — | Your OpenRouter API key |
| `OPENROUTER_MODEL` | `google/gemini-2.0-flash-exp:free` | Model to use |

### `frontend/.env` (optional)
| Variable | Default | Description |
|---|---|---|
| `VITE_RUNTIME_URL` | `http://localhost:3001/api/copilotkit` | CopilotKit proxy URL |

---

## Evaluation Notes

This project was built to evaluate whether CopilotKit is a good fit for adding a conversational UI layer to an existing deep agent. Key observations:

- **`useCoAgent`** provides clean bidirectional state sync — the form and agent share one state object with no manual wiring
- **`STATE_SNAPSHOT` / `STATE_DELTA`** from AG-UI make real-time form updates elegant — emit events from Python and React re-renders
- **Dynamic form schema** from the agent means the frontend is truly presentation-only
- The proxy server adds one extra service to manage, but it's a thin layer
- OpenRouter free-tier models work well for extraction tasks; for production, a stronger model improves accuracy
