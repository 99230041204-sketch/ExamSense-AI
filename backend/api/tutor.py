"""
tutor.py — API endpoint for the AI Tutor chatbot.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from backend.tutor.chatbot import chat_with_user

router = APIRouter(prefix="/api", tags=["tutor"])


class ChatRequest(BaseModel):
    user_id: int
    message: str


@router.post("/tutor/chat")
def tutor_chat(payload: ChatRequest):
    response = chat_with_user(payload.user_id, payload.message)
    return {"response": response}