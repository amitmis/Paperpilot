from typing import Literal
from pydantic import BaseModel, Field


class ResearchQuery(BaseModel):

    intent: Literal[
        "search_papers",
        "summarize_paper",
        "compare_papers",
        "explain_methodology",
        "find_related_work",
        "clarification_required"
    ]

    keywords: list[str]

    sources: list[
        Literal["arxiv", "pubmed"]
    ]

    search_queries: list[str]

    max_results: int = Field(
        default=5,
        ge=1,
        le=20
    )

    year_from: int | None = None

    year_to: int | None = None

    summarize: bool = False

    clarification_question: str | None = None


from pydantic import BaseModel, Field
from typing import Literal


class ResearchRequest(BaseModel):

    user_query: str = Field(
        min_length=1,
        max_length=5000
    )


class ResearchResponse(BaseModel):

    request_id: str

    status: Literal["success"]
    trace_id: str

    user_query: str

    response: str

    execution_time: float