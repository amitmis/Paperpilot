import json
import time
import logging

from typing import Callable, Awaitable

from agent_framework import (
    AgentMiddleware,
    AgentContext,
    AgentResponse,
    Message,
)


logger = logging.getLogger(__name__)


class AgentErrorMiddleware(AgentMiddleware):

    def __init__(
        self,
        agent_name: str,
        critical: bool = True
    ):
        self.agent_name = agent_name
        self.critical = critical

    async def process(
        self,
        context: AgentContext,
        call_next: Callable[[], Awaitable[None]]
    ) -> None:

        start_time = time.perf_counter()

        try:

            await call_next()

            logger.info(
                "[Agent] %s completed successfully",
                self.agent_name
            )

        except Exception as e:

            logger.exception(
                "[Agent] %s execution failed",
                self.agent_name
            )

            # Critical agent: propagate failure
            if self.critical:
                raise

            # Non-critical agent: return structured failure
            error_response = {
                "status": "failed",
                "agent_name": self.agent_name,
                "error_type": type(e).__name__,
                "message": "Agent execution failed.",
                "data": None
            }

            context.result = AgentResponse(
                messages=[
                    Message(
                        role="assistant",
                        text=json.dumps(error_response),
                        author_name=self.agent_name
                    )
                ]
            )

        finally:

            duration = time.perf_counter() - start_time

            logger.info(
                "[Agent] %s execution time: %.2f seconds",
                self.agent_name,
                duration
            )