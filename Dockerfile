FROM python:3.11-slim AS deps-builder
WORKDIR /app
RUN python -m venv /venv
ENV PATH="/venv/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim AS production
WORKDIR /app

RUN groupadd -r appuser && useradd -r -g appuser appuser

COPY --from=deps-builder /venv /venv
ENV PATH="/venv/bin:$PATH"


COPY templates ./templates
COPY static ./static
COPY app.py .

RUN chown -R appuser:appuser /app
USER appuser


EXPOSE 5000
CMD ["python3", "app.py"]




