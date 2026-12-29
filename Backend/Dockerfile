FROM node:22-bookworm-slim AS frontend-build
WORKDIR /src/frontend

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY frontend/app ./app
COPY frontend/components ./components
COPY frontend/hooks ./hooks
COPY frontend/lib ./lib
COPY frontend/next.config.js frontend/postcss.config.js frontend/tailwind.config.js ./

ENV NEXT_PUBLIC_API_BASE_URL=/api/v1
RUN npm run build

FROM python:3.12-slim AS backend
WORKDIR /app/backend

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app

COPY --from=frontend-build /src/frontend/out /app/frontend/out

EXPOSE 8000

CMD ["sh", "-c", "python -m uvicorn app.serve:app --host 0.0.0.0 --port ${PORT:-8000}"]
