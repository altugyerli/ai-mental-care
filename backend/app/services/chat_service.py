from typing import List, Dict, Optional, Any
from datetime import datetime
import uuid
from sqlalchemy.orm import Session
from app.services.mood_service import MoodService
from app.services.profile_service import ProfileService
from app.agents.mental_health_agent import MentalHealthAgent
from app.models.conversation import Conversation, Message
import logging

logger = logging.getLogger(__name__)


class ChatService:
    """Service for handling chat interactions with mental health AI agents"""

    _agent_instance = None
    
    def __init__(self, db: Session):
        self.db = db
        # Lazy loading - agent is only created when needed
        self._agent = None
        self.mood_service = MoodService(db)
        self.profile_service = ProfileService(db)
    
    @property
    def agent(self):
        """Lazy load the MentalHealthAgent to avoid startup errors"""
        if self._agent is None:
            try:
                self._agent = MentalHealthAgent()
            except Exception as e:
                logger.error(f"Failed to initialize MentalHealthAgent: {e}")
                raise
        return self._agent

    async def process_message(
        self,
        user_id: int,
        message: str,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a user message and return AI response

        Args:
            user_id: User ID
            message: User's message
            conversation_id: Optional existing conversation ID

        Returns:
            Dict containing response message, conversation_id, and suggestions
        """
        try:
            logger.info(f"Processing message for user {user_id}, conversation_id: {conversation_id}")
            # Create or get conversation
            if conversation_id:
                conversation = self.db.query(Conversation).filter(
                    Conversation.id == conversation_id,
                    Conversation.user_id == user_id
                ).first()
                if not conversation:
                    # Conversation not found, create a new one instead of raising error
                    logger.warning(f"Conversation {conversation_id} not found for user {user_id}, creating new conversation")
                    conversation = Conversation(
                        id=str(uuid.uuid4()),
                        user_id=user_id,
                        title=self._generate_conversation_title(message),
                        created_at=datetime.utcnow(),
                        updated_at=datetime.utcnow()
                    )
                    self.db.add(conversation)
                    self.db.commit()
            else:
                conversation = Conversation(
                    id=str(uuid.uuid4()),
                    user_id=user_id,
                    title=self._generate_conversation_title(message),
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                self.db.add(conversation)
                self.db.commit()

            # Save user message
            user_message = Message(
                id=str(uuid.uuid4()),
                conversation_id=conversation.id,
                role="user",
                content=message,
                timestamp=datetime.utcnow()
            )
            self.db.add(user_message)

            # Analyze sentiment for better response
            sentiment_analysis = await self.agent.analyze_sentiment(message)

            # Get context and user profile
            history = self._get_conversation_history(conversation.id)
            profile = await self.profile_service.get_or_create_profile(user_id)
            profile_dict = profile.to_dict()

            # Get AI response with context and profile
            ai_response_content, ai_thoughts = await self.agent.generate_response(
                message=message,
                conversation_history=history,
                user_profile=profile_dict
            )

            # Save AI response
            ai_message = Message(
                id=str(uuid.uuid4()),
                conversation_id=conversation.id,
                role="assistant",
                content=ai_response_content,
                thoughts=ai_thoughts,
                timestamp=datetime.utcnow()
            )
            self.db.add(ai_message)

            # Update conversation
            conversation.updated_at = datetime.utcnow()
            self.db.commit()

            # Get suggestions for next steps
            suggestions = await self.agent.get_suggestions(message)
            
            # Analyze overall emotional state based on conversation history
            logger.info(f"Analyzing overall emotional state for conversation {conversation.id}")
            overall_state = await self.agent.analyze_overall_state(
                conversation_history=self._get_conversation_history(conversation.id),
                current_sentiment=sentiment_analysis
            )
            logger.info(f"Overall emotional state analysis complete: {overall_state.get('overall_mood', 'unknown')}, summary: {overall_state.get('emotional_summary', 'N/A')[:50]}")

            response_data = {
                "message": {
                    "id": ai_message.id,
                    "role": "assistant",
                    "content": ai_response_content,
                    "timestamp": ai_message.timestamp.isoformat(),
                    "conversation_id": conversation.id,
                    "emotional_state": overall_state,  # Include emotional state per message
                    "thoughts": ai_thoughts
                },
                "conversation_id": conversation.id,
                "suggestions": suggestions,
                "sentiment_analysis": sentiment_analysis,
                "overall_emotional_state": overall_state
            }
            
            # Save mood state to history
            try:
                await self.mood_service.save_mood_state(
                    user_id=user_id,
                    overall_state=overall_state,
                    conversation_id=conversation.id,
                    message_id=ai_message.id
                )
                logger.info(f"Mood state saved for user {user_id}")
            except Exception as mood_error:
                logger.warning(f"Failed to save mood state: {mood_error}")

            # 8. Update profile from discovery if AI found new info
            if "discovered_profile_info" in overall_state:
                try:
                    await self.profile_service.update_discovery_info(
                        user_id, 
                        overall_state["discovered_profile_info"]
                    )
                except Exception as p_error:
                    logger.warning(f"Failed to update discovery info: {p_error}")
            
            logger.info(f"Successfully processed message, returning conversation_id: {conversation.id}")
            return response_data

        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            self.db.rollback()
            raise

    async def get_user_conversations(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Get all conversations for a user

        Args:
            user_id: User ID

        Returns:
            List of conversation summaries
        """
        try:
            conversations = self.db.query(Conversation).filter(
                Conversation.user_id == user_id
            ).order_by(Conversation.updated_at.desc()).all()

            result = []
            for conv in conversations:
                # Get last message for preview
                last_message = self.db.query(Message).filter(
                    Message.conversation_id == conv.id
                ).order_by(Message.timestamp.desc()).first()

                result.append({
                    "conversation_id": conv.id,
                    "title": conv.title,
                    "created_at": conv.created_at.isoformat(),
                    "updated_at": conv.updated_at.isoformat(),
                    "last_message": last_message.content[:100] + "..." if last_message and len(last_message.content) > 100 else last_message.content if last_message else None,
                    "messages": None  # Summary mode - no full messages
                })

            return result

        except Exception as e:
            logger.error(f"Error fetching conversations: {str(e)}")
            raise

    async def get_conversation(
        self,
        conversation_id: str,
        user_id: int
    ) -> Optional[Dict[str, Any]]:
        """
        Get full conversation with message history

        Args:
            conversation_id: Conversation ID
            user_id: User ID for authorization

        Returns:
            Full conversation data or None if not found
        """
        try:
            conversation = self.db.query(Conversation).filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            ).first()

            if not conversation:
                return None

            messages = self.db.query(Message).filter(
                Message.conversation_id == conversation_id
            ).order_by(Message.timestamp.asc()).all()

            logger.info(f"get_conversation: Found {len(messages)} messages for conversation {conversation_id}")
            
            messages_list = [
                {
                    "id": msg.id,
                    "role": msg.role,
                    "content": msg.content,
                    "thoughts": msg.thoughts,
                    "timestamp": msg.timestamp.isoformat(),
                    "conversation_id": msg.conversation_id
                }
                for msg in messages
            ]
            
            logger.info(f"get_conversation: Returning conversation with {len(messages_list)} messages")
            
            return {
                "conversation_id": conversation.id,
                "title": conversation.title,
                "created_at": conversation.created_at.isoformat(),
                "updated_at": conversation.updated_at.isoformat(),
                "messages": messages_list
            }

        except Exception as e:
            logger.error(f"Error fetching conversation: {str(e)}")
            raise

    async def delete_conversation(self, conversation_id: str, user_id: int) -> bool:
        """
        Delete a conversation and all its messages

        Args:
            conversation_id: Conversation ID
            user_id: User ID for authorization

        Returns:
            True if deleted, False if not found
        """
        try:
            conversation = self.db.query(Conversation).filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            ).first()

            if not conversation:
                return False

            # Delete all messages in conversation
            self.db.query(Message).filter(
                Message.conversation_id == conversation_id
            ).delete()

            # Delete conversation
            self.db.delete(conversation)
            self.db.commit()

            return True

        except Exception as e:
            logger.error(f"Error deleting conversation: {str(e)}")
            self.db.rollback()
            raise

    async def submit_feedback(
        self,
        conversation_id: str,
        user_id: int,
        feedback: Dict[str, Any]
    ) -> bool:
        """
        Submit feedback for a conversation

        Args:
            conversation_id: Conversation ID
            user_id: User ID
            feedback: Feedback data

        Returns:
            True if submitted successfully
        """
        try:
            # In a real implementation, you'd store feedback in database
            # For now, just log it
            logger.info(f"Feedback received for conversation {conversation_id}: {feedback}")
            return True

        except Exception as e:
            logger.error(f"Error submitting feedback: {str(e)}")
            raise

    def _get_conversation_history(self, conversation_id: str) -> List[Dict[str, str]]:
        """Get conversation history for context"""
        messages = self.db.query(Message).filter(
            Message.conversation_id == conversation_id
        ).order_by(Message.timestamp.asc()).all()

        return [
            {"role": msg.role, "content": msg.content}
            for msg in messages[-10:]  # Last 10 messages for context
        ]

    def _generate_conversation_title(self, first_message: str) -> str:
        """Generate a title for the conversation based on first message"""
        # Simple title generation - in production, use AI for better titles
        words = first_message.split()[:5]
        title = " ".join(words)
        return title if len(title) <= 50 else title[:47] + "..."
