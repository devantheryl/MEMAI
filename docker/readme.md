# Déploiement de ChromaDB via Docker  
# ChromaDB Deployment via Docker

Ce dossier contient tout le nécessaire pour déployer un serveur ChromaDB avec persistance locale des données.  
This folder contains everything needed to deploy a ChromaDB server with local data persistence.

---

## Contenu | Contents

- `Dockerfile` : image Docker basée sur Python 3.11 avec ChromaDB installé.  
  Docker image based on Python 3.11 with ChromaDB installed.

- `docker-compose.yml` : configuration pour lancer le serveur avec persistance.  
  Configuration for launching the server with persistent storage.

- `start_chromadb.sh` : script de démarrage pour Linux/WSL.  
  Startup script for Linux/WSL.

- `deploy.ps1` : script PowerShell pour Windows.  
  PowerShell script for Windows.

---

## Démarrage rapide | Quick Start

### Sous Windows (PowerShell) | On Windows (PowerShell)

1. Ouvrir PowerShell  
   Open PowerShell

2. Se placer dans le dossier  
   Navigate to the folder:
   ```powershell
   cd chemin\vers\le\dossier\docker
   cd path\to\docker\folder
   ```

3. Autoriser temporairement l’exécution des scripts  
   Temporarily allow script execution:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   ```

4. Lancer le script  
   Run the script:
   ```powershell
   .\deploy.ps1
   ```

---

### Sous Linux / WSL | On Linux / WSL

1. Rendre le script exécutable  
   Make the script executable:
   ```bash
   chmod +x deploy.sh
   ```

2. Lancer le script  
   Run it:
   ```bash
   ./deploy.sh
   ```

---

## Persistance des données | Data Persistence

Les vecteurs et métadonnées sont stockés dans le dossier `./chroma_data`, monté comme volume Docker.  
Vectors and metadata are stored in the `./chroma_data` folder, which is mounted as a Docker volume.  
Ce dossier est conservé entre les redémarrages.  
This folder is preserved across restarts.

---

## Accès au serveur | Server Access

Par défaut, le serveur ChromaDB est accessible à l’adresse :  
By default, the ChromaDB server is available at:
```
http://localhost:8000
```

---

## Personnalisation | Customization

Les variables suivantes peuvent être modifiées dans `docker-compose.yml` :  
The following environment variables can be modified in `docker-compose.yml`:

- `CHROMA_PORT` : port d'exposition du serveur (par défaut : 8000)  
  The server’s exposed port (default: 8000)

- `CHROMA_PATH` : chemin du dossier contenant les données (par défaut : `/chroma_data`)  
  Path to the data folder inside the container (default: `/chroma_data`)
