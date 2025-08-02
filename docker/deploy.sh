#!/bin/bash

# create de dir if necessary
mkdir -p ./chroma_data

echo "Construction de l'image Docker..."
docker-compose build

echo "Lancement de ChromaDB (en arrière-plan)..."
docker-compose up -d

echo "ChromaDB est lancé sur http://localhost:8000"
