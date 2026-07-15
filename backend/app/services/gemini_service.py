import time
from typing import Type, TypeVar
from pydantic import BaseModel
from google import genai
from google.genai import types
from google.genai.errors import APIError
from backend.app.config import settings
from backend.app.utils.logging import logger

T = TypeVar("T", bound=BaseModel)

class GeminiService:
    _client = None

    @classmethod
    def get_client(cls) -> genai.Client:
        """Returns or creates the Google GenAI client instance."""
        if cls._client is None:
            if not settings.GEMINI_API_KEY:
                logger.error("GEMINI_API_KEY is not configured in settings or environment!")
                raise ValueError("GEMINI_API_KEY is missing. Please configure it in your .env file.")
            logger.info("Initializing Google GenAI SDK Client.")
            cls._client = genai.Client(api_key=settings.GEMINI_API_KEY)
        return cls._client

    @classmethod
    def generate_text(cls, prompt: str, system_instruction: str = None) -> str:
        """
        Generates text using the Gemini API.
        
        Returns:
            The generated text response.
        """
        client = cls.get_client()
        try:
            config = types.GenerateContentConfig(
                temperature=settings.TEMPERATURE,
                max_output_tokens=settings.MAX_TOKENS,
                system_instruction=system_instruction
            )
            logger.info(f"Calling Gemini API (model: {settings.MODEL_NAME}) for text generation.")
            response = client.models.generate_content(
                model=settings.MODEL_NAME,
                contents=prompt,
                config=config
            )
            return response.text or ""
        except APIError as e:
            logger.error(f"Gemini API Error: {e}")
            raise RuntimeError(f"Gemini API error occurred: {e}")
        except Exception as e:
            logger.error(f"Error calling Gemini: {e}")
            raise e

    @classmethod
    def generate_structured(cls, prompt: str, response_schema: Type[T], system_instruction: str = None) -> T:
        """
        Generates structured JSON data conforming to a specific Pydantic schema using Gemini.
        
        Returns:
            An instance of the response_schema Pydantic model.
        """
        client = cls.get_client()
        try:
            config = types.GenerateContentConfig(
                temperature=settings.TEMPERATURE,
                response_mime_type="application/json",
                response_schema=response_schema,
                system_instruction=system_instruction
            )
            logger.info(f"Calling Gemini API (model: {settings.MODEL_NAME}) for structured output.")
            response = client.models.generate_content(
                model=settings.MODEL_NAME,
                contents=prompt,
                config=config
            )
            
            # Since Gemini SDK parses JSON natively into Pydantic models when response_schema is passed,
            # we can inspect the response and parse it. If response.text is empty, raise error.
            text_response = response.text
            if not text_response:
                raise ValueError("Empty response received from Gemini.")
            
            # Parse response text back into the schema structure
            return response_schema.model_validate_json(text_response)
            
        except APIError as e:
            logger.error(f"Gemini API Error: {e}")
            raise RuntimeError(f"Gemini API error occurred during structured generation: {e}")
        except Exception as e:
            logger.error(f"Error generating structured data: {e}")
            raise e
