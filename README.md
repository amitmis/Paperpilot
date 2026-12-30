# PaperPilot — Agentic AI Research Assistant

PaperPilot is a multi-agent research assistant built using **Microsoft Agent Framework (MAF)**. It retrieves scientific literature from arXiv and PubMed, coordinates specialized agents, and generates consolidated research responses with summaries and source citations.

The project demonstrates end-to-end AI engineering, from agent development and orchestration to observability, evaluation, containerization and GitOps-based deployment.

## Features

- Specialized agents for query understanding, literature retrieval and synthesis.
- Structured agent outputs using Pydantic.
- arXiv integration through the Model Context Protocol (MCP).
- PubMed integration through a native asynchronous Python tool.
- Sequential and concurrent multi-agent orchestration.
- Reusable agent and tool middleware for logging, execution tracking and error handling.
- Retry mechanisms and basic guardrails.
- FastAPI backend for exposing agentic workflows.
- OpenTelemetry and Langfuse integration for observability and traceability.
- DeepEval-based evaluation of responses, individual agents and tool calls.
- Docker, Kubernetes (Kind), GitHub Actions, GHCR and Argo CD deployment workflow.

## System Architecture

```mermaid
flowchart TD
    U[User query] --> API[FastAPI]
    API --> Q[Query Agent]
    Q --> A[arXiv Agent]
    Q --> P[PubMed Agent]
    A <-->|MCP tools| AR[arXiv MCP Server]
    P <-->|Python tool / HTTPX| PUB[PubMed API]
    A --> S[Synthesis Agent]
    P --> S
    S --> R[Research response]
    Q -.-> M[Agent and tool middleware]
    A -.-> M
    P -.-> M
    S -.-> M
    M -.-> E[DeepEval evaluation]
    API -.-> O[OpenTelemetry]
    O --> L[Langfuse]
```

### Agent Responsibilities

| Agent | Responsibility |
|---|---|
| Query Agent | Understands research intent and extracts keywords, search queries, publication filters and paper limits. |
| arXiv Agent | Retrieves relevant papers using arXiv MCP tools. |
| PubMed Agent | Retrieves biomedical literature through the PubMed API. |
| Synthesis Agent | Consolidates research findings, removes duplicates and generates summaries with citations. |

The Query Agent, concurrent research workflow and Synthesis Agent execute sequentially. The arXiv and PubMed agents execute concurrently using MAF's `ConcurrentBuilder`. The research workflow is wrapped using `as_agent()` and integrated into the `SequentialBuilder` workflow. In the current orchestration, both research agents run; conditional source routing is a future refinement.

## Technology Stack

| Category | Technologies |
|---|---|
| Language and dependencies | Python, uv |
| Agent framework | Microsoft Agent Framework |
| LLM | OpenAI |
| Structured outputs | Pydantic |
| Tools and integration | MCP, HTTPX, PubMed API |
| Reliability | Middleware, Tenacity |
| Backend | FastAPI |
| Observability | OpenTelemetry, Langfuse |
| Evaluation | DeepEval |
| Containerization and orchestration | Docker, Kubernetes, Kind |
| CI/CD and GitOps | GitHub Actions, GitHub Container Registry, Argo CD |

## Project Structure

Key modules and directories (representative structure):

```text
agent_demo/
├── agents/                 # Specialized agents and orchestrator
│   ├── query_agent.py
│   ├── arxiv_agent.py
│   ├── pubmed_agent.py
│   ├── synthesis_agent.py
│   └── orchestrator.py
├── tools/                  # Native Python tools
│   └── pubmed_tool.py
├── middlewares/            # Agent and tool middleware
├── evals/                  # Response, tool and agent evaluation
├── src/                    # Schemas and application components
├── utils/                  # Model client and shared utilities
├── k8s/                    # Kubernetes manifests
├── argocd/                 # Argo CD application configuration
├── .github/workflows/     # GitHub Actions CI workflow
├── Dockerfile
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting Started

### Prerequisites

- Python (version specified in `pyproject.toml`)
- uv and uvx
- OpenAI API credentials
- Langfuse credentials if observability is enabled
- Docker, kubectl and Kind for local Kubernetes deployment

### Local Setup

```bash
git clone https://github.com/amitmis/agent_demo.git
cd agent_demo
uv sync --locked
```

Check out the branch containing the desired PaperPilot implementation if it is not the default branch.

Create a local `.env` file and configure your model client:

```dotenv
OPENAI_KEY=your_openai_api_key
MODEL_NAME=your_openai_model
```

For Langfuse, add the credentials and endpoint expected by the observability configuration. DeepEval's default OpenAI judge may require the separate `OPENAI_API_KEY` variable; configure it for the chosen evaluator model.

### Run the Research Workflow

```bash
uv run python agents/orchestrator.py
```

The arXiv MCP server is launched through `MCPStdioTool` using `uvx arxiv-mcp-server`. Its lifecycle is managed by the asynchronous context manager in the orchestrator.

Example query:

> Find three recent research papers about applications of LLMs in cancer research. Summarize their main contributions and provide links to the original papers.

To run the API locally, start Uvicorn with the FastAPI application module used in your checkout (for example, `uv run uvicorn main:app --host 0.0.0.0 --port 8000` if the entry point is `main.py`). Open `http://localhost:8000/docs` to explore the API when the service is running.

## Middleware and Reliability

Agent middleware intercepts individual agent runs. Function middleware intercepts native and MCP tool invocations. These reusable components handle logging, execution timing, failure handling, basic guardrail checks and capture of execution information without embedding those responsibilities in agent prompts.

## Evaluation and Observability

| Evaluation scope | Example metrics |
|---|---|
| End-to-end response | Answer relevancy, task fulfillment |
| Tool execution | Tool correctness, argument correctness, required tool coverage |
| Individual agents | Intent extraction, schema validity, research relevance, synthesis quality |
| Evidence grounding | Faithfulness and citation accuracy (extension) |

OpenTelemetry captures execution traces, while Langfuse provides a platform for inspecting traces, spans, latency and other available telemetry. DeepEval provides both built-in and custom evaluation metrics.

The project explores offline evaluation and the design of asynchronous, sampled online evaluation. Automated online evaluation, persistent evaluation workers and score-to-trace integration are follow-up enhancements rather than verified production capabilities.

## Deployment and CI/CD

```mermaid
flowchart LR
    D[Developer] --> G[GitHub Repository]
    G --> CI[GitHub Actions]
    CI --> B[Build and validate image]
    B --> R[GHCR]
    R --> M[Update image tag in Git]
    M --> A[Argo CD]
    A --> K[Kubernetes / Kind]
    R --> K
    K --> S[Kubernetes Service]
```

The deployment workflow uses Docker images tagged with the Git commit SHA, published to GHCR, and Kubernetes manifests managed through Argo CD. Multi-architecture builds support ARM64 development environments and AMD64 runners.

Kubernetes resources include Deployments, Services, ConfigMaps, Secrets, health probes and rolling updates. HPA configuration and automatic GitOps rollout validation are further operational checks.

To build a local image:

```bash
docker build -t paperpilot:local .
```

Inspect the Kubernetes resources after deployment:

```bash
kubectl get pods,deployments,services
kubectl rollout status deployment/paperpilot-deployment
kubectl port-forward svc/paperpilot-service 8000:80
```

Configure the application Secrets and GHCR image-pull credentials in the target namespace before deploying a private registry image. Use the tracked Git branch and manifests configured in the Argo CD Application resource. 