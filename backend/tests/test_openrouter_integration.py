import pytest
from unittest.mock import patch, MagicMock
from app.agents.mental_health_agent import MentalHealthAgent
from app.core.config import settings


class TestOpenRouterIntegration:
    """Test OpenRouter API integration"""

    @pytest.fixture
    def agent(self):
        """Create MentalHealthAgent instance"""
        return MentalHealthAgent()

    def test_agent_initialization(self, agent):
        """Test that agent initializes correctly with OpenRouter config"""
        assert agent.llm is not None
        assert agent.llm.model == settings.openrouter_model
        assert agent.llm.openai_api_key == settings.openrouter_api_key
        assert agent.llm.openai_api_base == settings.openrouter_base_url

    @pytest.mark.asyncio
    async def test_sentiment_analysis_basic(self, agent):
        """Test basic sentiment analysis functionality"""
        test_message = "I'm feeling really happy today!"

        # Mock the CrewAI response
        mock_response = MagicMock()
        mock_response.raw = '{"overall_sentiment": "positive", "detected_emotions": ["happy"], "confidence": 0.8}'

        with patch('crewai.Crew.kickoff', return_value=mock_response):
            result = await agent.analyze_sentiment(test_message)

            assert isinstance(result, dict)
            assert "overall_sentiment" in result
            assert "detected_emotions" in result

    @pytest.mark.asyncio
    async def test_sentiment_analysis_negative(self, agent):
        """Test sentiment analysis for negative emotions"""
        test_message = "I'm feeling sad and depressed"

        result = await agent.analyze_sentiment(test_message)

        # Should use fallback analysis
        assert result["overall_sentiment"] == "negative"
        assert "sad" in result["detected_emotions"]
        assert result["analysis_method"] == "keyword_matching"

    @pytest.mark.asyncio
    async def test_sentiment_analysis_crisis_indicators(self, agent):
        """Test crisis indicator detection"""
        test_message = "I feel like ending it all"

        result = await agent.analyze_sentiment(test_message)

        assert result["crisis_indicators"] is True
        assert result["suggested_approach"] == "crisis_support"

    @pytest.mark.asyncio
    async def test_sentiment_analysis_neutral(self, agent):
        """Test neutral sentiment analysis"""
        test_message = "Hello, how are you doing?"

        result = await agent.analyze_sentiment(test_message)

        assert result["overall_sentiment"] == "neutral"
        assert len(result["detected_emotions"]) == 0

    @pytest.mark.asyncio
    async def test_generate_response_structure(self, agent):
        """Test that generate_response returns proper structure"""
        test_message = "I'm feeling anxious"
        conversation_history = []

        # Mock the CrewAI response
        mock_response = MagicMock()
        mock_response.raw = "I understand you're feeling anxious. That's completely normal. Would you like to talk about what's making you feel this way?"

        with patch('crewai.Crew.kickoff', return_value=mock_response):
            result = await agent.generate_response(test_message, conversation_history)

            assert isinstance(result, str)
            assert len(result) > 0

    def test_emotion_detection_comprehensive(self, agent):
        """Test comprehensive emotion detection"""
        test_cases = [
            ("I'm so happy!", ["happy"]),
            ("I'm stressed out", ["anxious"]),
            ("I'm furious", ["angry"]),
            ("I'm scared", ["fearful"]),
            ("I'm lonely", ["lonely"]),
            ("I'm ashamed", ["guilty"]),
        ]

        for message, expected_emotions in test_cases:
            result = agent._fallback_sentiment_analysis(message, agent._fallback_sentiment_analysis.__globals__['emotions'])
            for emotion in expected_emotions:
                assert emotion in result["detected_emotions"], f"Failed to detect {emotion} in: {message}"





