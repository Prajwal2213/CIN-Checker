
FROM python:3.12-slim AS backend
WORKDIR /app/backend
COPY backend/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt
COPY Backend/app ./app
COPY --from=frontend-build /src/frontend/out /app/frontend/out
EXPOSE 8000

CMD ["sh", "-c", "python -m uvicorn app.serve:app --host 0.0.0.0 --port ${PORT:-8000}"]