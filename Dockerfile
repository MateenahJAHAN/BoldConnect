FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY synapse_mcp/ synapse_mcp/
COPY data/ data/
COPY scripts/ scripts/

ARG MODEL_DOWNLOAD=0
RUN if [ "$MODEL_DOWNLOAD" = "1" ]; then \
        python scripts/download_zenodo.py --output-dir /app/data/zenodo; \
    fi

ENV SYNAPSE_LIBRARY_PATH=/app/data/approved_drugs_sample.csv

CMD ["python", "-m", "synapse_mcp.server"]
