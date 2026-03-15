FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_REQUIRE_HASHES=0

RUN apt-get update \
	&& apt-get install -y --no-install-recommends curl wget ca-certificates libglib2.0-0 libgl1 \
	&& rm -rf /var/lib/apt/lists/*

COPY api/requirements.txt /app/api/requirements.txt
RUN pip install --no-cache-dir -r /app/api/requirements.txt

COPY scripts/download_model.sh /app/scripts/download_model.sh
COPY api/main.py /app/api/main.py

RUN chmod +x /app/scripts/download_model.sh \
	&& mkdir -p /app/models /app/output \
	&& /app/scripts/download_model.sh

EXPOSE 8000

CMD ["bash", "-c", "/app/scripts/download_model.sh && uvicorn api.main:app --host 0.0.0.0 --port 8000"]
