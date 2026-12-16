from typing import Callable, Awaitable
from agent_framework import AgentMiddleware, AgentContext


class GuardrailViolation(Exception):
    pass


class GuardrailMiddleware(AgentMiddleware):
    """Validates agent input and output."""

    def __init__(self, max_input_length: int = 50000):
        self.max_input_length = max_input_length

    async def process(
        self,
        context: AgentContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:

        # Input guardrails
        for message in context.messages:

            if message.role != "user":
                continue

            text = message.text or ""
            print(f"[Guardrails] Validating input : {(text)} ")

            if len(text) > self.max_input_length:
                raise GuardrailViolation(
                    "Input exceeds allowed length."
                )

        print("[Guardrails] Input validation passed")

        await call_next()

        # Output guardrails for non-streaming responses
        if not context.stream:

            if context.result is None:
                raise GuardrailViolation(
                    "Agent returned no response."
                )

            if not context.result.text:
                raise GuardrailViolation(
                    "Agent returned an empty response."
                )
            print(f"[Guardrails] Validating output : {(context.result.text)} ")

        print("[Guardrails] Output validation passed")