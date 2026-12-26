import os

from groq import Groq

DEFAULT_MODEL = "openai/gpt-oss-20b"


class LLMClient:
    def __init__(self, model_name: str = None):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("Définissez la variable GROQ_API_KEY.")
        self.client = Groq(api_key=api_key, timeout=30)
        self.model_name = model_name or os.getenv("GROQ_MODEL", DEFAULT_MODEL)

    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_completion_tokens=1500,
        )
        return response.choices[0].message.content or ""
