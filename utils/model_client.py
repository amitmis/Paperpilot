from agent_framework.openai import OpenAIChatClient
import dotenv
import os
dotenv.load_dotenv()  # Load environment variables from .env file

OPENAI_KEY = os.getenv("OPENAI_KEY")
MODEL_NAME = os.getenv("MODEL_NAME")

def get_openai_client() -> OpenAIChatClient:
    client = OpenAIChatClient(
        api_key=OPENAI_KEY,
        model=MODEL_NAME,
)
    return client