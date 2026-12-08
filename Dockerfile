FROM node:24-alpine AS frontend

WORKDIR /workspace
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_PATH=/data/career_academy.db

WORKDIR /app
COPY backend/ /app/backend/
RUN python -m pip install --no-cache-dir ./backend \
    && mkdir -p /data
COPY --from=frontend /workspace/dist /app/dist

WORKDIR /app/backend
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
