FROM python:3.11-slim

# Dependencias de sistema (Pillow y utilidades)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libjpeg62-turbo libjpeg-dev zlib1g-dev curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Instalar dependencias Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código
COPY app.py printer.py renderers.py ./

# Variables por defecto (puedes sobreescribirlas en compose)
ENV SERVICE_BIND=0.0.0.0
ENV SERVICE_PORT=5000
ENV SERVICE_TOKEN=

EXPOSE 5000

# Gunicorn sirviendo Flask
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "app:app"]
