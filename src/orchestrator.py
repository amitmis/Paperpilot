import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "agents"))

from agent_framework import AgentResponse, MCPStdioTool

from agent_framework.orchestrations import (
    SequentialBuilder,
    ConcurrentBuilder,
)

from query_agent import queryagent
from synthesis_agent import synthesisagent
from arxiv_agent import arxivagent
from pubmed_agent import pubmedagent


async def pipeline(user_query: str) -> str:

    async with MCPStdioTool(
        name="arxiv",
        command="uvx",
        args=["arxiv-mcp-server"]
    ) as arxiv_mcp:

        # 1. Initialize agents

        query_agent = queryagent()

        arxiv_agent = arxivagent(arxiv_mcp)

        pubmed_agent = pubmedagent()

        synthesis_agent = synthesisagent()

        # 2. Build concurrent research workflow

        workflow_parallel = ConcurrentBuilder(
            participants=[
                arxiv_agent,
                pubmed_agent
            ]
        ).build()

        # 3. Convert workflow into an agent

        research_agent = workflow_parallel.as_agent(
            name="ParallelResearchAgent"
        )

        # 4. Build sequential workflow

        workflow_sequential = SequentialBuilder(
            participants=[
                query_agent,
                research_agent,
                synthesis_agent
            ]
        ).build()

        # 5. Execute complete workflow

        events = await workflow_sequential.run(
            user_query
        )

        # 6. Extract final response

        outputs = events.get_outputs()

        if not outputs:
            raise RuntimeError(
                "Workflow returned no output."
            )

        final: AgentResponse = outputs[-1]

        return final.text


if __name__ == "__main__":

    user_query = """
    Give the latest research papers on the
    applications of LLMs in cancer research.
    """

    result = asyncio.run(pipeline(user_query))

    print("===== Final Response =====")
    print(result)