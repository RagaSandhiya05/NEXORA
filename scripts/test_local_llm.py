import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

BASE_URL = os.getenv(
    "LM_STUDIO_BASE_URL",
    "http://127.0.0.1:1234/v1"
)

API_KEY = os.getenv("LM_STUDIO_API_KEY", "lm-studio")
MODEL_ID = os.getenv("LLM_MODEL", "").strip()


def main():

    print("\nConnecting to LM Studio...")

    client = OpenAI(
        base_url=BASE_URL,
        api_key=API_KEY,
        timeout=180.0
    )

    print("\nChecking available models...")

    models = client.models.list().data

    if not models:
        raise RuntimeError("No loaded models found in LM Studio.")

    available_models = [model.id for model in models]

    for model in available_models:
        print("Available:", model)

    if not MODEL_ID or "REPLACE" in MODEL_ID:
        raise RuntimeError(
            "Please update LLM_MODEL in your .env file "
            "with the model ID shown above."
        )

    if MODEL_ID not in available_models:
        raise RuntimeError(
            f"Configured model '{MODEL_ID}' is not loaded. "
            f"Available models: {available_models}"
        )

    print("\nSending test prompt...")

    response = client.chat.completions.create(
        model=MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": (
                    "Reply briefly: "
                    "NEXORA local LLM is ready. /no_think"
                )
            }
        ],
        temperature=0.1,
        max_tokens=100
    )

    answer = response.choices[0].message.content

    print("\nModel response:")
    print(answer)

    if not answer:
        raise RuntimeError("The model returned an empty response.")

    print("\n===================================")
    print(" NEXORA LLM CONNECTION SUCCESSFUL")
    print("===================================")


if __name__ == "__main__":
    main()
