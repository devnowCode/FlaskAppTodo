# lightweight python image compatible arm/x86
FROM python:3.9-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc libjpeg-dev zlib1g-dev \
  && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/data /app/static/uploads

ENV DB_FILE=/app/data/tasks.db
ENV UPLOAD_FOLDER=/app/static/uploads
EXPOSE 5000

CMD ["python", "app.py"]

