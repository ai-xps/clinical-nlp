FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir . && mkdir -p /app/artifacts && chown 10001:10001 /app/artifacts

ENV CLINICAL_NLP_DATA=/app/artifacts
USER 10001:10001
EXPOSE 8088
CMD ["python", "-c", "from clinical_nlp.compute_config import get_compute_config; get_compute_config(); import uvicorn; uvicorn.run('clinical_nlp.service.app:app', host='0.0.0.0', port=8088, access_log=False)"]
