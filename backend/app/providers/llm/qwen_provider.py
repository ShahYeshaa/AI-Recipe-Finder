import json
import re
import requests
from app.core.config import settings
from app.providers.llm.base_llm_provider import (
    BaseLLMProvider
)

class QwenProvider(BaseLLMProvider):

    def __init__(self):

        self.base_url = (
            settings.OLLAMA_BASE_URL
        )

        self.model = (
            settings.QWEN_MODEL
        )

    def generate(
        self,
        prompt: str,
        temperature: float = 0.1
    ) -> str:

        url = (
            f"{self.base_url}/api/chat"
        )
        print(url)
        payload = {
            "model": self.model,
            "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }

        try:
            response = requests.post(
                url,
                json=payload,
                timeout=300
            )

            response.raise_for_status()

            data = response.json()
            print(data)
            return data["message"]["content"].strip()

        except requests.RequestException as e:

            raise RuntimeError(f"Qwen request failed: {e}")

    def generate_json(
        self,
        prompt: str,
        temperature: float = 0.1
    ) -> dict:

        response = self.generate(
            prompt=prompt,
            temperature=temperature
        )

        cleaned_response = (
            self._clean_json_response(
                response
            )
        )
        try:
            return json.loads(
                cleaned_response
            )
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON returned by model.\n"f"Response: {response}\n"f"Error: {e}")

    @staticmethod
    def _clean_json_response(
        response: str
    ) -> str:

        response = response.strip()

        response = re.sub(
            r"^```json\s*",
            "",
            response,
            flags=re.IGNORECASE
        )

        response = re.sub(
            r"^```\s*",
            "",
            response
        )

        response = re.sub(
            r"\s*```$",
            "",
            response
        )

        response = response.strip()

        return response