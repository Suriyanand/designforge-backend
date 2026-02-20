"""
AI Chat Router
Handles chat interactions about generated code
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.chat_service import get_chat_service

router = APIRouter(prefix="/api/chat", tags=["AI Chat"])

class ChatMessage(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str

class ChatRequest(BaseModel):
    question: str
    generated_code: dict
    chat_history: Optional[List[ChatMessage]] = None

class ChatResponse(BaseModel):
    response: str
    role: str = "assistant"

@router.post("/ask", response_model=ChatResponse)
async def ask_about_code(request: ChatRequest):
    """
    Ask a question about generated code
    
    Args:
        question: User's question
        generated_code: The generated code for context
        chat_history: Previous conversation
        
    Returns:
        AI response
    """
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )
    
    chat_service = get_chat_service()
    
    # Convert chat history to dict format
    history = None
    if request.chat_history:
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.chat_history
        ]
    
    # Get AI response
    response = await chat_service.chat_about_code(
        question=request.question,
        generated_code=request.generated_code,
        chat_history=history
    )
    
    return ChatResponse(response=response)

@router.get("/suggestions")
async def get_chat_suggestions():
    """Get suggested questions users can ask"""
    return {
        "suggestions": [
            "How do I add authentication to this app?",
            "Explain how the backend API works",
            "How can I add a dark mode toggle?",
            "What database tables were created?",
            "How do I deploy this to production?",
            "Can you explain the frontend components?",
            "How do I add form validation?",
            "What's the best way to add more API endpoints?",
        ]
    }