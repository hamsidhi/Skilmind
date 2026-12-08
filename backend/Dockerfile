# SkillMind API: FastAPI + the Deno/Pyodide exam sandbox.
FROM node:22-slim AS sandbox
WORKDIR /sb
COPY sandbox/package.json sandbox/package-lock.json ./
RUN npm ci --omit=dev

FROM denoland/deno:bin-2.9.6 AS deno

FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    SKILLMIND_ENV=production SKILLMIND_DENO=/usr/local/bin/deno DENO_DIR=/tmp/deno
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY --from=deno /deno /usr/local/bin/deno
COPY --from=sandbox /sb/node_modules ./sandbox/node_modules
COPY sandbox/runner.mjs ./sandbox/
COPY app ./app
RUN useradd --create-home skillmind
USER skillmind
EXPOSE 8000
# --proxy-headers: rate limits see the visitor's real IP behind the host's load balancer.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
