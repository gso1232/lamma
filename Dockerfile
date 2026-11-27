# Lamma in a container:
#   docker build -t lamma .
#   docker run -p 8000:8000 lamma        then open http://localhost:8000
FROM python:3.12-slim

WORKDIR /app
RUN pip install --no-cache-dir "flask>=3.0" "gunicorn>=22.0"
COPY src ./src

ENV PYTHONPATH=/app/src \
    LAMMA_DEMO=1
EXPOSE 8000

# one worker: SQLite is a single file, and the test week is small
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "lamma:create_app()"]
