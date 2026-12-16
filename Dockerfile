# Base image
FROM python:3.13-slim

# Install uv 
RUN pip install --no-cache-dir uv

# Set working directory
WORKDIR /app

# Python environment configuration
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
# ENV PATH="/app/.venv/bin:$PATH"

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --locked --no-dev --no-install-project

# Copy application source code
COPY . .

# Install project, if applicable
RUN uv sync --locked --no-dev

# Expose FastAPI port
EXPOSE 8000

# Start application
CMD ["uv", "run", "--no-sync", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]