"""
API Server Interface
=====================
A FastAPI server exposing AI-OS over HTTP, so it can be used from any
device on your network (mobile, other apps, the GUI dashboard, etc.).

Run:
    uvicorn interfaces.api_server:app --host 0.0.0.0 --port 8000

All endpoints are free/local -- no paid hosting required, run on your
own machine or any free-tier host (e.g. Render, Railway, Fly.io free
tiers, or just localhost).
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi import FastAPI
from pydantic import BaseModel
from core.kernel import Kernel

app = FastAPI(title="AI-OS API", version="20.0")
kernel = Kernel()


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    response: str


@app.get("/")
def root():
    return {"name": "AI-OS", "version": "20.0", "status": "running"}


@app.get("/skills")
def list_skills():
    return {"skills": kernel.plugins.list_skills()}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    response = kernel.process(req.message, session_id=req.session_id)
    return ChatResponse(response=response)


@app.get("/memory/{session_id}")
def get_memory(session_id: str, limit: int = 20):
    return {"messages": kernel.memory.get_recent(session_id, limit=limit)}


@app.get("/notes")
def get_notes():
    return {"notes": kernel.memory.list_notes()}


@app.get("/reminders")
def get_reminders():
    return {"reminders": kernel.memory.list_reminders()}


@app.on_event("shutdown")
def shutdown_event():
    kernel.shutdown()
