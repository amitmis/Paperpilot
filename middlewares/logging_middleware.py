
from agent_framework import AgentMiddleware, AgentContext
import time

class LoggingAgentMiddleware(AgentMiddleware):
    """Agent middleware that logs execution."""

    async def process(
        self,
        context: AgentContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:
        print(f"{context.agent.name} Starting execution")
        start_time = time.perf_counter()

        await call_next()
        duration = time.perf_counter() - start_time
        print(f"{context.agent.name} Execution completed in {duration:.2f} seconds")