import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


class LLMService:

    def __init__(
        self,
        model: str = "nvidia/nemotron-3-ultra-550b-a55b:free"
    ):

        api_key = os.getenv(
            "api"
        )

        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY is not configured"
            )

        self.client = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )

        self.model = model

    def generate(
        self,
        prompt: str
    ):
        

        response = self.client.responses.create(
            model=self.model,
            input=prompt
        )


        return response.output_text