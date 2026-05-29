"""
LLM Service: Groq API Integration for the AI Patient Recovery System.

This module provides a unified interface to Groq's free LLMs.
Supports streaming and non-streaming responses with error handling.
"""

import asyncio
from typing import Optional, List, AsyncGenerator
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from app.core.config import settings
from app.core.logger import logger
from app.core.constants import EMERGENCY_KEYWORDS


class GroqLLMService:
    """
    Groq LLM Service using free models.
    
    Supports:
    - llama3-70b-versatile (free, high quality)
    - mixtral-8x7b-32768 (free, fast)
    
    Features:
    - Async/await support
    - Error handling and retries
    - Streaming responses
    - Emergency detection
    """
    
    def __init__(self):
        """Initialize the Groq LLM service."""
        if not settings.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY not configured. "
                "Get your free key from: https://console.groq.com/keys"
            )
        
        self.model = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            max_tokens=settings.LLM_MAX_TOKENS,
            timeout=30,
        )
        
        logger.info(
            f"[OK] Groq LLM Service initialized with model: {settings.LLM_MODEL}"
        )
    
    async def generate_response(
        self,
        messages: List[BaseMessage],
        system_prompt: Optional[str] = None,
    ) -> str:
        """
        Generate a synchronous LLM response.
        
        Args:
            messages: List of conversation messages
            system_prompt: Optional system prompt to prepend
            
        Returns:
            str: Generated response text
            
        Example:
            >>> service = GroqLLMService()
            >>> messages = [HumanMessage(content="Hello!")]
            >>> response = await service.generate_response(messages)
        """
        try:
            # Prepend system prompt if provided
            if system_prompt:
                messages = [SystemMessage(content=system_prompt)] + messages
            
            logger.debug(f"Generating response for {len(messages)} messages")
            
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.model.invoke(messages)
            )
            
            logger.debug(f"Response generated: {response.content[:100]}...")
            return response.content
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise
    
    async def stream_response(
        self,
        messages: List[BaseMessage],
        system_prompt: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Generate a streaming LLM response.
        
        Args:
            messages: List of conversation messages
            system_prompt: Optional system prompt to prepend
            
        Yields:
            str: Chunks of generated response text
            
        Example:
            >>> service = GroqLLMService()
            >>> messages = [HumanMessage(content="Tell me a story")]
            >>> async for chunk in service.stream_response(messages):
            ...     print(chunk, end="", flush=True)
        """
        try:
            if system_prompt:
                messages = [SystemMessage(content=system_prompt)] + messages
            
            logger.debug("Starting streaming response generation")
            
            # Stream in thread pool
            loop = asyncio.get_event_loop()
            
            async def stream_chunks():
                stream = self.model.stream(messages)
                for chunk in stream:
                    if chunk.content:
                        yield chunk.content
            
            async for chunk in stream_chunks():
                yield chunk
                
        except Exception as e:
            logger.error(f"Error in stream response: {str(e)}")
            raise
    
    def detect_emergency(self, text: str) -> bool:
        """
        Detect emergency keywords in user input.
        
        Args:
            text: User input text
            
        Returns:
            bool: True if emergency detected
        """
        text_lower = text.lower()
        has_emergency = any(
            keyword in text_lower for keyword in EMERGENCY_KEYWORDS
        )
        
        if has_emergency:
            logger.warning(f"[ALERT] Emergency keyword detected: {text[:100]}...")
        
        return has_emergency
    
    async def extract_appointment_info(self, text: str) -> dict:
        """
        Extract appointment scheduling information from user input.
        
        Args:
            text: User input containing appointment info
            
        Returns:
            dict: Extracted appointment details
        """
        extraction_prompt = SystemMessage(
            content="""Extract appointment scheduling information from the user input.
            
Return a JSON with:
- date: (YYYY-MM-DD if mentioned, else null)
- time: (HH:MM if mentioned, else null)
- type: (appointment type if mentioned, else "general checkup")
- notes: (any special requests)

Only extract factual information present in the text."""
        )
        
        messages = [extraction_prompt, HumanMessage(content=text)]
        response = await self.generate_response(messages)
        
        logger.debug(f"Extracted appointment info: {response}")
        return {"raw_response": response}
    
    async def generate_patient_profile_update(
        self,
        current_profile: str,
        conversation: List[BaseMessage],
    ) -> str:
        """
        Generate an updated patient profile based on conversation.
        
        Args:
            current_profile: Current patient profile text
            conversation: Recent conversation messages
            
        Returns:
            str: Updated profile information
        """
        system_prompt = f"""Update the patient profile with new information from the conversation.

CURRENT PROFILE:
{current_profile}

ANALYZE FOR:
1. Appointment history (dates, times)
2. Medical preferences or concerns
3. Previous treatments
4. Medication usage
5. Follow-up needs

Keep only verified medical details. Summarize clearly."""
        
        response = await self.generate_response(
            conversation,
            system_prompt=system_prompt
        )
        
        return response
    
    async def check_model_health(self) -> bool:
        """
        Check if the Groq API is accessible.
        
        Returns:
            bool: True if API is healthy
        """
        try:
            test_message = [HumanMessage(content="Hello")]
            response = await self.generate_response(test_message)
            
            if response:
                logger.info("[OK] Groq API health check passed")
                return True
        except Exception as e:
            logger.error(f"[ERROR] Groq API health check failed: {str(e)}")
            return False


# Global LLM service instance
_llm_service: Optional[GroqLLMService] = None


async def get_llm_service() -> GroqLLMService:
    """
    Get or create the global LLM service instance (Dependency Injection).
    
    Returns:
        GroqLLMService: The LLM service instance
        
    Example:
        >>> service = await get_llm_service()
        >>> response = await service.generate_response([HumanMessage(content="Hi")])
    """
    global _llm_service
    
    if _llm_service is None:
        _llm_service = GroqLLMService()
    
    return _llm_service
