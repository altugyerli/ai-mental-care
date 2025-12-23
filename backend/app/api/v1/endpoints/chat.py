from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from app.api.deps import get_current_user
from app.models.user import User
from app.services.chat_service import ChatService
from app.core.database import get_db
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Pydantic models
class ChatMessage(BaseModel):
    id: Optional[str] = None
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[str] = None
    conversation_id: Optional[str] = None
    emotional_state: Optional[Dict[str, Any]] = None
    thoughts: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    message: ChatMessage
    conversation_id: str
    suggestions: Optional[List[str]] = None
    sentiment_analysis: Optional[Dict[str, Any]] = None
    overall_emotional_state: Optional[Dict[str, Any]] = None

class ConversationHistory(BaseModel):
    conversation_id: str
    title: str
    messages: Optional[List[ChatMessage]] = None
    created_at: str
    updated_at: str
    last_message: Optional[str] = None


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Send a chat message and get AI response
    """
    try:
        logger.info(f"Chat request received from user {current_user.id}, conversation_id: {request.conversation_id}, message length: {len(request.message)}")
        chat_service = ChatService(db)
        response = await chat_service.process_message(
            user_id=current_user.id,
            message=request.message,
            conversation_id=request.conversation_id
        )
        logger.info(f"Chat response sent, conversation_id: {response.get('conversation_id')}")
        logger.info(f"Full response keys: {list(response.keys()) if isinstance(response, dict) else 'Not a dict'}")
        logger.info(f"Response type: {type(response)}")
        # Ensure conversation_id is present
        if 'conversation_id' not in response or response.get('conversation_id') is None:
            logger.error(f"ERROR: conversation_id is missing or None in response! Response: {response}")
            raise HTTPException(status_code=500, detail="Internal error: conversation_id missing from response")
        return response
    except ValueError as e:
        # Conversation not found or validation error
        if "Conversation not found" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")


@router.get("/conversations", response_model=List[ConversationHistory])
async def get_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's conversation history
    """
    try:
        chat_service = ChatService(db)
        conversations = await chat_service.get_user_conversations(current_user.id)
        return conversations
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch conversations: {str(e)}")


@router.get("/conversations/{conversation_id}", response_model=ConversationHistory)
async def get_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get specific conversation with full message history
    """
    try:
        chat_service = ChatService(db)
        conversation = await chat_service.get_conversation(conversation_id, current_user.id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conversation
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch conversation: {str(e)}")


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a conversation
    """
    try:
        chat_service = ChatService(db)
        success = await chat_service.delete_conversation(conversation_id, current_user.id)
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return {"message": "Conversation deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete conversation: {str(e)}")


@router.post("/conversations/{conversation_id}/feedback")
async def submit_feedback(
    conversation_id: str,
    feedback: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submit feedback for a conversation
    """
    try:
        chat_service = ChatService(db)
        success = await chat_service.submit_feedback(
            conversation_id,
            current_user["id"],
            feedback
        )
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return {"message": "Feedback submitted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit feedback: {str(e)}")
