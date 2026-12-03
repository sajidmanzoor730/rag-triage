FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m app && mkdir /data && chown app /data
COPY triage ./triage
COPY src ./src
COPY data ./data
USER app
ENV TRIAGE_DB=/data/triage.db
EXPOSE 8000
CMD ["uvicorn","triage.api:app","--host","0.0.0.0","--port","8000"]
