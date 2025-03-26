# insert_note.py
import datetime
from azure_openai import generate_embedding
from azure_search import upload_note

def insert_sample_note():
    note_content = "Discussion sur le projet Y et les prochaines étapes à suivre."
    
    note = {
        "id": "note-001",
        "actif": True,
        "created_at": datetime.datetime.utcnow().isoformat(),
        "last_modified": datetime.datetime.utcnow().isoformat(),
        "due_date": (datetime.datetime.utcnow() + datetime.timedelta(days=7)).isoformat(),
        "title": "Réunion avec le client X",
        "content": note_content,
        "theme": "Réunion",
        "tags": ["client", "projet Y", "suivi"],
        "people": ["Alice", "Bob"],
        "source": "Réunion Teams",
        "importance": "haute",
        "related_project": "Projet Y",
        "location": "Bureau",
        "image_url": "https://<ton-storage>.blob.core.windows.net/images/reunion1.png",
        "attachments": [
            "https://<ton-storage>.blob.core.windows.net/docs/compte-rendu.pdf"
        ],
        "embedding": generate_embedding(note_content)
    }
    
    result = upload_note(note)
    print("Résultat de l'insertion:", result)

if __name__ == "__main__":
    insert_sample_note()
