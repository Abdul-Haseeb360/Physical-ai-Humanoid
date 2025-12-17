import pytest
from unittest.mock import Mock, patch, MagicMock
from backend.src.rag_agent.api.models import QueryRequest, AgentResponse, SourceReference
from backend.src.rag_agent.agent import RAGAgent


class TestRAGAgent:
    def setup_method(self):
        """Set up test fixtures before each test method."""
        with patch('backend.src.rag_agent.agent.openai.OpenAI'):
            self.agent = RAGAgent()

    def test_generate_response_success(self):
        """Test successful response generation with context."""
        query = "What are the principles of robotics?"
        context = [
            {
                "content": "Robotics combines principles of mechanical engineering, electrical engineering, and computer science.",
                "source_document": "ch01_introduction",
                "section": "Chapter 1: Introduction",
                "similarity_score": 0.85
            }
        ]
        user_context = "I'm studying for my robotics exam"

        # Mock the OpenAI client response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message = Mock()
        mock_response.choices[0].message.content = "Robotics combines principles of mechanical engineering, electrical engineering, and computer science."

        with patch.object(self.agent.client.chat.completions, 'create', return_value=mock_response):
            result = self.agent.generate_response(query, context, user_context)

        assert isinstance(result, AgentResponse)
        assert result.answer is not None
        assert len(result.sources) == 1
        assert isinstance(result.sources[0], SourceReference)
        assert result.sources[0].document_id == "ch01_introduction"
        assert result.sources[0].similarity_score == 0.85

    def test_format_context_for_agent(self):
        """Test context formatting for the agent."""
        context = [
            {
                "content": "Robotics is the intersection of multiple fields.",
                "source_document": "ch01",
                "section": "Chapter 1",
                "similarity_score": 0.9
            }
        ]

        formatted = self.agent._format_context_for_agent(context)
        assert "Source 1:" in formatted
        assert "Robotics is the intersection of multiple fields." in formatted
        assert "ch01" in formatted
        assert "0.9" in formatted

    def test_create_system_message(self):
        """Test system message creation."""
        message = self.agent._create_system_message()
        assert "helpful assistant" in message
        assert "grounded in the provided context" in message

    def test_create_user_message(self):
        """Test user message creation."""
        query = "What is robotics?"
        context = "Robotics is the intersection of multiple fields."
        user_context = "For my exam"

        message = self.agent._create_user_message(query, context, user_context)
        assert query in message
        assert context in message
        assert user_context in message

    def test_create_sources_from_context(self):
        """Test creating source references from context."""
        context = [
            {
                "content": "Robotics combines principles of mechanical engineering.",
                "source_document": "ch01_introduction",
                "section": "Chapter 1: Introduction",
                "similarity_score": 0.85
            }
        ]

        sources = self.agent._create_sources_from_context(context)
        assert len(sources) == 1
        assert sources[0].document_id == "ch01_introduction"
        assert sources[0].similarity_score == 0.85
        assert "Robotics combines principles" in sources[0].content_snippet

    def test_calculate_confidence(self):
        """Test confidence calculation."""
        context = [
            {"similarity_score": 0.9},
            {"similarity_score": 0.7},
            {"similarity_score": 0.8}
        ]

        confidence = self.agent._calculate_confidence(context)
        # Average is 0.8, with 3 sources (source factor = 1.0)
        # Confidence = (0.8 * 0.7) + (1.0 * 0.3) = 0.56 + 0.3 = 0.86
        assert 0.8 < confidence < 0.9  # Should be around 0.86

    def test_calculate_confidence_empty_context(self):
        """Test confidence calculation with empty context."""
        confidence = self.agent._calculate_confidence([])
        assert confidence == 0.0