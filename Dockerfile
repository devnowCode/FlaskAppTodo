# Usa un'immagine Python leggera compatibile ARM/x86
FROM python:3.9-slim

# Imposta la directory di lavoro
WORKDIR /app

# Copia i file del progetto nel container
COPY . /app

# Crea una cartella persistente per il database
RUN mkdir -p /app/data

# Installa Flask (puoi aggiungere altre dipendenze in un requirements.txt)
RUN pip install --no-cache-dir flask

# Imposta una variabile d'ambiente per il percorso del DB
ENV DB_FILE=/app/data/tasks.db

# Verifica che SQLite sia disponibile
RUN python -c "import sqlite3; print('SQLite funziona correttamente!')"

# Espone la porta 5000
EXPOSE 5000

# Avvia l'app Flask
CMD ["python", "app.py"]

