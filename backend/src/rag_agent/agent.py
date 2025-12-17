import openai
from typing import List, Dict, Any, Optional
from backend.src.rag_agent.config.settings import settings
from backend.src.rag_agent.api.models import QueryRequest, AgentResponse, SourceReference
from backend.src.rag_agent.utils.helpers import setup_logger, generate_query_id
import logging

# Set up logger
logger = setup_logger(__name__, settings.log_level)

# Initialize OpenAI client
client = openai.OpenAI(api_key=settings.openai_api_key)


class RAGAgent:
    """
    RAG Agent implementation using OpenAI Agents SDK
    """

    def __init__(self):
        self.client = client
        logger.info("RAG Agent initialized")

    def generate_response(self, query: str, context: List[Dict[str, Any]], user_context: Optional[str] = None) -> AgentResponse:
        """
        Generate a response to a query using the provided context

        Args:
            query: The user's natural language query
            context: List of context passages retrieved from the vector database
            user_context: Additional context provided by the user

        Returns:
            AgentResponse: The generated response with sources
        """
        try:
            # Format the context for the agent
            context_text = self._format_context_for_agent(context)

            # Create the system message with instructions for the agent
            system_message = self._create_system_message()

            # Create the user message with query and context
            user_message = self._create_user_message(query, context_text, user_context)

            # Call the OpenAI API to generate a response
            response = self.client.chat.completions.create(
                model="gpt-4-turbo",  # Using GPT-4 Turbo for better reasoning
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,  # Lower temperature for more consistent, factual responses
                max_tokens=1000,
                timeout=settings.query_timeout_seconds
            )

            # Extract the answer from the response
            answer = response.choices[0].message.content

            # Create source references from the context
            sources = self._create_sources_from_context(context)

            # Generate a confidence score based on context relevance
            confidence = self._calculate_confidence(context)

            # Create and return the agent response
            agent_response = AgentResponse(
                answer=answer,
                sources=sources,
                confidence=confidence,
                query_id=generate_query_id()
            )

            logger.info(f"Generated response for query with ID: {agent_response.query_id}")
            return agent_response

        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise

    def _format_context_for_agent(self, context: List[Dict[str, Any]]) -> str:
        """
        Format the retrieved context for the agent
        """
        formatted_context = []
        for i, ctx in enumerate(context):
            formatted_context.append(
                f"Source {i+1}: {ctx.get('content', '')}\n"
                f"Document: {ctx.get('source_document', 'Unknown')}\n"
                f"Section: {ctx.get('section', 'Unknown')}\n"
                f"Similarity Score: {ctx.get('similarity_score', 0.0)}\n"
            )
        return "\n".join(formatted_context)

    def _create_system_message(self) -> str:
        """
        Create the system message with instructions for the agent
        """
        return (
            "You are a helpful assistant that answers questions based on provided context. "
            "Your responses should be accurate, concise, and grounded in the provided context. "
            "If the context doesn't contain enough information to answer the question, "
            "acknowledge this limitation and suggest what kind of information would be needed. "
            "Always cite the specific sources that support your answer. "
            "Be clear about what comes from the context versus what is general knowledge."
        )

    def _create_user_message(self, query: str, context: str, user_context: Optional[str] = None) -> str:
        """
        Create the user message with query and context
        """
        message = f"Query: {query}\n\n"
        if user_context:
            message += f"Additional Context: {user_context}\n\n"
        message += f"Context:\n{context}\n\n"
        message += "Please provide a comprehensive answer based on the context provided, citing the specific sources that support your answer."
        return message

    def _create_sources_from_context(self, context: List[Dict[str, Any]]) -> List[SourceReference]:
        """
        Create source references from the context
        """
        sources = []
        for ctx in context:
            source = SourceReference(
                document_id=ctx.get('source_document', 'unknown'),
                content_snippet=ctx.get('content', '')[:200] + "..." if len(ctx.get('content', '')) > 200 else ctx.get('content', ''),
                section=ctx.get('section', ''),
                similarity_score=ctx.get('similarity_score', 0.0)
            )
            sources.append(source)
        return sources

    def _calculate_confidence(self, context: List[Dict[str, Any]]) -> float:
        """
        Calculate a confidence score based on the context quality
        """
        if not context:
            return 0.0

        # Calculate average similarity score
        total_score = sum(ctx.get('similarity_score', 0.0) for ctx in context)
        avg_score = total_score / len(context)

        # Confidence is based on average similarity and number of sources
        num_sources = len(context)
        source_factor = min(num_sources / 3.0, 1.0)  # Cap at 1.0 for 3+ sources

        confidence = (avg_score * 0.7) + (source_factor * 0.3)
        return min(confidence, 1.0)  # Ensure confidence is between 0 and 1