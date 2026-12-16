import logging

from dotenv import load_dotenv

from langfuse import get_client

from agent_framework.observability import (
    enable_instrumentation
)


logger = logging.getLogger(__name__)


def configure_observability():

    load_dotenv()

    # Initialize Langfuse OpenTelemetry infrastructure
    langfuse = get_client()

    # Enable Microsoft Agent Framework instrumentation
    enable_instrumentation()

    logger.info("Observability configured successfully")

    return langfuse