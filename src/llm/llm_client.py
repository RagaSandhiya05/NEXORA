import os

from dotenv import load_dotenv
from openai import OpenAI


class LLMClient:
    """Client for generating responses using a local LM Studio model."""

    def __init__(self):
        load_dotenv()

        self.base_url = os.getenv(
            "LM_STUDIO_BASE_URL",
            "http://127.0.0.1:1234/v1"
        )

        self.api_key = os.getenv(
            "LM_STUDIO_API_KEY",
            "lm-studio"
        )

        self.model = os.getenv("LLM_MODEL")

        if not self.model:
            raise ValueError(
                "LLM_MODEL is missing from the .env file."
            )

        self.client = OpenAI(
            base_url=self.base_url,
            api_key=self.api_key,
            timeout=120.0
        )

    def generate(
        self,
        prompt: str,
        system_prompt: str = "You are NEXORA, a helpful document intelligence assistant.",
        temperature: float = 0.2,
        max_tokens: int = 800
    ) -> str:
        """Generate a response using the configured local LLM."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )

            answer = response.choices[0].message.content

            if not answer:
                raise RuntimeError("The LLM returned an empty response.")

            return answer.strip()

        except Exception as error:
            raise RuntimeError(
                f"Local LLM generation failed: {error}"
            ) from error

    def test_connection(self) -> bool:
        """Check whether the configured local model is accessible."""

        try:
            self.client.models.retrieve(self.model)
            return True

        except Exception as error:
            raise RuntimeError(
                f"Could not connect to model '{self.model}': {error}"
            ) from error
