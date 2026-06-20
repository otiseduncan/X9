FROM python:3.12-slim
WORKDIR /workspace
COPY backend/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY backend /workspace/backend
WORKDIR /workspace/backend
EXPOSE 9099
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "9099"]
