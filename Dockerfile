FROM python:3.10-slim

WORKDIR /app

RUN pip install --no-cache-dir Flask Pillow

COPY app.py .
COPY templates/ ./templates/

EXPOSE 8080

CMD ["python", "app.py"]