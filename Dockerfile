FROM python:3.12-slim@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FI_PROJECT_ROOT=/app FI_APP_STATE=/state
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements-app-lock.txt ./
RUN python -m pip install --no-cache-dir -r requirements-app-lock.txt
COPY pyproject.toml ./
COPY src ./src
RUN python -m pip install --no-build-isolation --no-deps . && useradd --uid 10001 --create-home research
COPY config ./config
COPY artifacts ./artifacts
COPY data ./data
COPY dashboard.py ./
RUN mkdir /state && chown research:research /state
USER research
EXPOSE 8000 8501
CMD ["python","-m","uvicorn","fi_platform.application.api:app","--host","0.0.0.0","--port","8000"]
