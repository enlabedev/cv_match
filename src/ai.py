import os
import logging
from abc import ABC, abstractmethod
from typing import Optional
from dotenv import load_dotenv

from google import genai
from google.genai import types

from openai import OpenAI

# Load env variables
load_dotenv()

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generates text based on the prompt."""
        pass

class GeminiProvider(AIProvider):
    def __init__(self, api_key: str, model_name: str = "gemini-3-flash-preview"):
        self.client = genai.Client(api_key=api_key)
        self.model = model_name

    def generate(self, prompt: str) -> str:
        try:
            response = self.client.models.generate_content(model=self.model, contents=types.Part.from_text(text=prompt))
            return response.text
        except Exception as e:
            logger.error(f"Gemini Error: {e}")
            raise RuntimeError(f"Gemini API failed: {e}")

class OpenRouterProvider(AIProvider):
    def __init__(self, api_key: str, model_name: str = "deepseek/deepseek-chat"):
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        self.model_name = model_name

    def generate(self, prompt: str) -> str:
        try:
            completion = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "user", "content": prompt},
                ],
            )
            return completion.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenRouter Error: {e}")
            raise RuntimeError(f"OpenRouter API failed: {e}")

def get_provider() -> AIProvider:
    provider_type = os.getenv("AI_PROVIDER", "gemini").lower()
    
    if provider_type == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not found in .env")
        model = os.getenv("AI_MODEL", "deepseek/deepseek-chat")
        return OpenRouterProvider(api_key, model)
    
    else: # Default to Gemini
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env")
        model = os.getenv("AI_MODEL", "gemini-3-flash-preview")
        return GeminiProvider(api_key, model)
