FROM python:3.12-slim@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    git openssh-client libgomp1 procps curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY requirements-app-lock.txt /tmp/requirements-app-lock.txt
RUN python -m pip install --no-cache-dir --require-hashes -r /tmp/requirements-app-lock.txt \
    && useradd --uid 1000 --create-home --shell /bin/bash research
USER research
CMD ["sleep", "infinity"]
