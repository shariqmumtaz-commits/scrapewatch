
FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p data reports

EXPOSE 8000 8001 8501

CMD ["uvicorn", "monitor_api:app", "--host", "0.0.0.0", "--port", "8001"]
