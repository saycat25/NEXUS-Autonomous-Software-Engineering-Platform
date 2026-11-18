FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
RUN addgroup --system nexus && adduser --system --ingroup nexus nexus
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir .
USER nexus
EXPOSE 8000
CMD ["uvicorn", "nexus.api.main:app", "--host", "127.0.0.1", "--port", "8000", "--app-dir", "src"]
