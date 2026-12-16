import json
import time
from typing import Callable, Awaitable

from agent_framework import (
    FunctionMiddleware,
    FunctionInvocationContext,
)


class ToolLoggingMiddleware(FunctionMiddleware):
    """Logs native function and MCP tool execution."""

    async def process(
        self,
        context: FunctionInvocationContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:

        tool_name = context.function.name

        print(f"[Tool] {tool_name} Starting execution")

        start_time = time.perf_counter()

        try:

            await call_next()

        except Exception as e:
            
            duration = time.perf_counter() - start_time

            print(
                f"[Tool] {tool_name} "
                f"Execution failed after {duration:.2f} seconds"
            )
            context.result = json.dumps({
                "status": "failed",
                "tool_name": tool_name,
                "error_type": type(e).__name__,
                "message": "Tool execution failed.",
                "data": None
            })
            print(f"[Tool] {tool_name} Error: {str(e)}")

        finally:

            duration = time.perf_counter() - start_time

            print(
                f"[Tool] {tool_name} "
                f"Execution time: {duration:.2f} seconds"
            )