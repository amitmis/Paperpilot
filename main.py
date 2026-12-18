import time
import logging

from uuid import uuid4

from fastapi import FastAPI, HTTPException

from src.orchestrator import pipeline
from src.schemas import ResearchRequest, ResearchResponse
from observability.telemetry import configure_observability
from opentelemetry import trace
from contextlib import asynccontextmanager

tracer = trace.get_tracer("paperpilot")

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)





@asynccontextmanager
async def lifespan(app: FastAPI):

    langfuse = configure_observability()

    app.state.langfuse = langfuse

    logger.info("PaperPilot application started")

    try:
        yield

    finally:
        langfuse.flush()

        logger.info("PaperPilot application stopped")

app = FastAPI(
    title="PaperPilot API",
    description="Multi-Agent Research Paper Assistant",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
async def root():

    return {
        "message": "Welcome to PaperPilot API",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():

    return {
        "status": "healthy"
    }


@app.post(
    "/research",
    response_model=ResearchResponse
)
async def research(request: ResearchRequest):

    request_id = str(uuid4())

    start_time = time.perf_counter()

    logger.info(
        "Request started: %s",
        request_id
    )
    with tracer.start_as_current_span("paperpilot.research") as span:

        span.set_attribute("request_id", request_id)
        span_context = span.get_span_context()

        trace_id = format(
            span_context.trace_id, "032x"
        )

        try:

            result = await pipeline(
                request.user_query
            )

            

            span.set_attribute(
                "paperpilot.status",
                "success"
            )

            execution_time = time.perf_counter() - start_time
            span.set_attribute(
                            "paperpilot.execution_time",
                            execution_time
                        )
            return ResearchResponse(
                request_id=request_id,
                status="success",
                user_query=request.user_query,
                trace_id=trace_id,
                response=result,
                execution_time=round(execution_time, 2)
            )

        except Exception:

            logger.exception(
                "Request failed: %s",
                request_id
            )

            raise HTTPException(
                status_code=500,
                detail={
                    "request_id": request_id,
                    "status": "failed",
                    "message": "Research execution failed."
                }
            )


@app.get("/health/live")
async def liveness():
    return {
        "status": "alive"
    }


@app.get("/health/ready")
async def readiness():
    return {
        "status": "ready"
    }