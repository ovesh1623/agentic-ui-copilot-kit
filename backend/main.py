"""
FastAPI application — exposes a single AG-UI compatible POST / endpoint.

The CopilotKit proxy server connects to this via HttpAgent.
"""

import os

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from ag_ui.core import RunAgentInput
from ag_ui.encoder import EventEncoder

from agent import run_agent

_api_key = os.getenv("GROQ_API_KEY", "")
if not _api_key or _api_key == "gsk_your-key-here":
    raise RuntimeError(
        "GROQ_API_KEY is not set. "
        "Copy backend/.env.example to backend/.env and add your key from console.groq.com/keys"
    )

app = FastAPI(
    title="CopilotKit Form-Filling Agent",
    description="AG-UI compatible deep agent that helps users fill forms conversationally.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")}


@app.post("/")
async def agent_endpoint(input_data: RunAgentInput, request: Request):
    accept = request.headers.get("accept", "text/event-stream")
    encoder = EventEncoder(accept=accept)

    return StreamingResponse(
        run_agent(input_data, encoder),
        media_type=encoder.get_content_type(),
    )
