FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy configs
COPY regex_filter_rules.json .
COPY config/qorvex_prompt_policy.yaml ./config/

# Copy Service Code
COPY core ./core
COPY utils ./utils
COPY *.py .

# Environment Defaults
ENV PORT=8000
ENV WORKERS=4

# Healthcheck
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Run
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port $PORT --workers $WORKERS"]
