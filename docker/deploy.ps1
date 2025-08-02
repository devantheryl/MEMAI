$DataDir = ".\chroma_data"
if (-not (Test-Path $DataDir)) {
    New-Item -ItemType Directory -Path $DataDir | Out-Null
    Write-Host "Dossier $DataDir créé"
}

# Build docker image
Write-Host " Construction de l'image Docker..."
docker-compose build

# Launch docker image
Write-Host "Lancement du serveur ChromaDB..."
docker-compose up -d

Write-Host "ChromaDB est lancé sur http://localhost:8000"