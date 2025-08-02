FROM python:3.11-slim

# Installation de chromadb
RUN pip install --no-cache-dir chromadb

# Création du dossier de travail
WORKDIR /app

# Script de démarrage
COPY start_chromadb.sh /app/start_chromadb.sh
RUN chmod +x /app/start_chromadb.sh

# Lancement du serveur
CMD ["/app/start_chromadb.sh"]
