"""
Agriculture Chatbot Routes
==========================
Exposes `POST /api/chat` for Gemini-powered farming questions.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from backend.services.chat_service import get_chat_response

router = APIRouter()


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Farmer question")
    history: Optional[List[ChatMessage]] = Field(default=[], description="Chat history")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Active crop/disease context")


@router.post("/api/chat")
async def chat_endpoint(payload: ChatRequest):
    """Send a farming question to the Gemini chatbot with optional prediction context."""
    try:
        formatted_history = [
            {"role": msg.role, "content": msg.content} for msg in (payload.history or [])
        ]
        reply = await run_in_threadpool(
            get_chat_response,
            message=payload.message,
            history=formatted_history,
            context=payload.context,
        )
        return {"success": True, "reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chatbot failed: {str(e)}")
