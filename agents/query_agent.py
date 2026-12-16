import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from middlewares.logging_middleware import LoggingAgentMiddleware
from middlewares.guardrail_middleware import GuardrailMiddleware
from middlewares.agent_error_middleware import AgentErrorMiddleware
from agent_framework import Agent
from utils.model_client import get_openai_client
from src.schemas import ResearchQuery


def queryagent() -> Agent:

    query_agent = Agent(
        client=get_openai_client(),
        name="QueryAgent",
        instructions="""
        You are the Query Understanding and Routing Agent.

        Your responsibilities:

        1. Understand the user's research intent.
        2. Extract relevant research keywords.
        3. Identify the research domain.
        4. Generate effective research search queries.
        5. Extract publication year filters.
        6. Extract the requested number of papers.
        7. Determine whether summarization is required.

        Source routing rules:

        - Select arxiv for AI, machine learning,
          computer science and engineering queries.

        - Select pubmed for biomedical, healthcare,
          pharmaceutical and life sciences queries.

        - Select both arxiv and pubmed for
          interdisciplinary research queries.

        - Request clarification if the query
          cannot be understood.

        Do not search for papers or answer research
        questions yourself.
        """,
        middleware=[LoggingAgentMiddleware(), AgentErrorMiddleware(agent_name="QueryAgent", critical=True), GuardrailMiddleware()],
        default_options={
            "response_format": ResearchQuery
        },
    )

    return query_agent


if __name__ == "__main__":
    import asyncio

    user_query = """
    Find three recent research papers about
    applications of LLMs in cancer research.
    """

    query_agent = queryagent()
    result = asyncio.run(query_agent.run(user_query))

    print(result.text)