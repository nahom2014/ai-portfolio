FROM python:3.12-slim

# Get the uv program from its official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

# Install the libraries first, so Docker can reuse this step when only the code changes
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY app.py agents.py tools.py guard.py ./

ENV PATH="/app/.venv/bin:$PATH"
ENV TZ=Asia/Tokyo

EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]