FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py ./
COPY skills ./skills

ENV MCP_TRANSPORT=http HOST=0.0.0.0 PORT=8080 LOG_FILE=""
RUN useradd --no-create-home app
USER app

EXPOSE 8080
CMD ["python", "server.py"]
