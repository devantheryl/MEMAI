# chat_memory.py
from azure_openai import generate_chat_completion, generate_embedding
from azure_search import search_notes_vector

class ChatMemory:
    def __init__(self, filter_query=None):
        self.messages = []
        self.filter_query = filter_query

    def add_user_message(self, content):
        self.messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content):
        self.messages.append({"role": "assistant", "content": content})

    def format_note_context(self, note):
        # Formatage complet de tous les champs retrievable de ta note
        context_parts = [
            f"Titre : {note.get('title', 'Sans titre')}",
            f"Contenu : {note.get('content', '')}",
            f"Thème : {note.get('theme', 'N/A')}",
            f"Priorité : {note.get('importance', 'N/A')}",
            f"Date création : {note.get('created_at', 'N/A')}",
            f"Date modification : {note.get('last_modified', 'N/A')}",
            f"Date butoir : {note.get('due_date', 'N/A')}",
            f"Actif : {note.get('actif', 'N/A')}",
            f"Source : {note.get('source', 'N/A')}",
            f"Projet associé : {note.get('related_project', 'N/A')}",
            f"Lieu : {note.get('location', 'N/A')}",
            f"Tags : {', '.join(note.get('tags', []))}",
            f"Personnes concernées : {', '.join(note.get('people', []))}",
            f"URL Image : {note.get('image_url', 'N/A')}",
            f"Attachments : {', '.join(note.get('attachments', []))}",
        ]
        return "\n".join(context_parts)

    def get_answer(self, user_input, top_k=3, temperature=0.2):
        # Embedding de la question utilisateur
        embedding = generate_embedding(user_input)
        notes = list(search_notes_vector(embedding, filter_query=self.filter_query, top=top_k))

        # Enrichir le contexte avec tous les champs retrievable
        context = "\n\n---\n\n".join([self.format_note_context(note) for note in notes])

        # Construction du prompt enrichi
        system_prompt = (
            "Tu réponds à l'utilisateur en te basant exclusivement sur les notes suivantes. "
            "Chaque note contient plusieurs champs utiles pour répondre précisément. "
            "Si la réponse ne figure pas clairement dans ces notes, indique-le.\n\n"
            f"Notes:\n\n{context}\n\n"
            "Historique de la conversation:\n"
        )

        # Historique conversationnel
        conversation_history = "\n".join([f"{msg['role']}: {msg['content']}" for msg in self.messages[-10:]])

        full_prompt = system_prompt + conversation_history

        # Appel à GPT-4o
        response = generate_chat_completion(
            messages=[
                {"role": "system", "content": full_prompt},
                {"role": "user", "content": user_input}
            ],
            temperature=temperature
        )

        return response, notes
