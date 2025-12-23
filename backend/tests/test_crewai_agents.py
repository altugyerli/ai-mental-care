import pytest
from unittest.mock import patch, MagicMock
from app.agents.mental_health_agent import MentalHealthAgent


class TestCrewAIAgents:
    """Test CrewAI agent system"""

    @pytest.fixture
    def agent(self):
        """Create MentalHealthAgent instance"""
        return MentalHealthAgent()

    def test_agents_initialization(self, agent):
        """Test that both agents are properly initialized"""
        assert agent.mental_health_agent is not None
        assert agent.companion_agent is not None

        # Check agent roles
        assert agent.mental_health_agent.role == "Mental Health Support Assistant"
        assert agent.companion_agent.role == "Supportive Companion"

    def test_agent_llm_configuration(self, agent):
        """Test that agents have LLM configured"""
        assert agent.mental_health_agent.llm is not None
        assert agent.companion_agent.llm is not None
        # CrewAI agents have their own LLM wrapper, so we just check they exist

    def test_mental_health_focused_detection(self, agent):
        """Test detection of mental health focused messages"""
        mental_health_messages = [
            "I'm feeling depressed",
            "I have anxiety",
            "I'm stressed about work",
            "I feel worthless",
            "I'm having panic attacks"
        ]

        for message in mental_health_messages:
            assert agent._is_mental_health_focused(message), f"Should detect mental health focus in: {message}"

    def test_non_mental_health_messages(self, agent):
        """Test detection of non-mental health messages"""
        regular_messages = [
            "Hello",
            "How are you?",
            "What's the weather like?",
            "Tell me a joke",
            "What's for dinner?"
        ]

        for message in regular_messages:
            assert not agent._is_mental_health_focused(message), f"Should not detect mental health focus in: {message}"

    @pytest.mark.asyncio
    async def test_get_suggestions_stress(self, agent):
        """Test suggestions for stress/anxiety"""
        message = "I'm feeling really stressed"
        suggestions = await agent.get_suggestions(message)

        assert isinstance(suggestions, list)
        assert len(suggestions) <= 3
        assert any("breathing" in suggestion.lower() or "relax" in suggestion.lower() for suggestion in suggestions)

    @pytest.mark.asyncio
    async def test_get_suggestions_sadness(self, agent):
        """Test suggestions for sadness/depression"""
        message = "I'm feeling sad"
        suggestions = await agent.get_suggestions(message)

        assert isinstance(suggestions, list)
        assert len(suggestions) <= 3

    @pytest.mark.asyncio
    async def test_get_suggestions_anger(self, agent):
        """Test suggestions for anger/frustration"""
        message = "I'm angry"
        suggestions = await agent.get_suggestions(message)

        assert isinstance(suggestions, list)
        assert len(suggestions) <= 3

    @pytest.mark.asyncio
    async def test_get_suggestions_generic(self, agent):
        """Test generic suggestions"""
        message = "Hello"
        suggestions = await agent.get_suggestions(message)

        assert isinstance(suggestions, list)
        assert len(suggestions) <= 3

    def test_context_building(self, agent):
        """Test conversation context building"""
        conversation_history = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"},
            {"role": "user", "content": "I'm feeling sad"}
        ]

        context = agent._build_context(conversation_history)

        assert "You: Hello" in context
        assert "Assistant: Hi there!" in context
        assert "You: I'm feeling sad" in context

    def test_empty_context_building(self, agent):
        """Test context building with empty history"""
        context = agent._build_context([])
        assert context == "This is the start of the conversation."

    @pytest.mark.asyncio
    async def test_generate_response_error_handling(self, agent):
        """Test error handling in response generation"""
        with patch('crewai.Crew.kickoff', side_effect=Exception("API Error")):
            result = await agent.generate_response("Test message", [])
            assert isinstance(result, str)
            assert len(result) > 0

    @pytest.mark.asyncio
    async def test_sentiment_analysis_error_handling(self, agent):
        """Test error handling in sentiment analysis"""
        with patch('crewai.Crew.kickoff', side_effect=Exception("API Error")):
            result = await agent.analyze_sentiment("Test message")
            assert isinstance(result, dict)
            assert "overall_sentiment" in result
            assert result["analysis_method"] == "keyword_matching"
