# chat_memory.py
from azure_openai import generate_chat_completion, generate_embedding
from azure_search import search_notes_vector
import json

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
            f"Thème : {', '.join(note.get('theme', []))}",
            f"Priorité : {note.get('importance', 'N/A')}",
            f"Date création : {note.get('created_at', 'N/A')}",
            f"Date modification : {note.get('last_modified', 'N/A')}",
            f"Date butoir : {note.get('due_date', 'N/A')}",
            f"Actif : {note.get('actif', 'N/A')}",
            f"Source : {note.get('source', 'N/A')}",
            f"Projet associé : {note.get('Linked_project', 'N/A')}",
            f"Lieu : {note.get('location', 'N/A')}",
            f"Tags : {', '.join(note.get('tags', []))}",
            f"Personnes concernées : {', '.join(note.get('people', []))}",
            f"URL Image : {', '.join(note.get('image_url', []))}",
            f"Attachments : {', '.join(note.get('attachments', []))}"
        ]
        return "\n".join(context_parts)

    def analyze_query_intent(self, user_input):
        """
        Analyse l'intention de la requête utilisateur pour déterminer les filtres à appliquer.
        """
        system_prompt = """
        Analysez la requête de l'utilisateur et déterminez les filtres à appliquer pour la recherche dans les notes.
        Identifiez les éléments suivants s'ils sont présents dans la requête:
        
        1. Type de note (tâche, événement, projet, décision, réunion, veille technologique, idée, documentation, recette)
        2. Personnes mentionnées
        3. Projet associé
        4. Importance/priorité (faible, moyenne, haute)
        5. Thème spécifique
        
        Répondez uniquement avec un objet JSON contenant les filtres identifiés, avec cette structure:
        {
            "type": "type de note identifié ou null",
            "people": ["personne1", "personne2"] ou [],
            "linked_project": "projet identifié ou null",
            "importance": "importance identifiée ou null",
            "theme": "thème identifié ou null"
        }
        """
        
        response = generate_chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {}
    
    def build_dynamic_filter(self, user_input):
        """
        Construit un filtre dynamique basé sur l'intention de la requête.
        """
        # Obtenir les filtres manuels déjà définis
        filters = []
        if self.filter_query:
            filters = self.filter_query.split(" and ")
        
        # Analyser l'intention de la requête
        intent = self.analyze_query_intent(user_input)
        
        # Ajouter des filtres dynamiques basés sur l'intention
        # Note: theme is not a filterable field
        # if intent.get("type"):
        #     filters.append(f"theme/any(t: t eq '{intent['type']}')")
        
        if intent.get("people") and len(intent["people"]) > 0:
            people_filters = [f"people/any(p: p eq '{person}')" for person in intent["people"]]
            filters.append(f"({' or '.join(people_filters)})")
        
        if intent.get("Linked_project"):
            filters.append(f"Linked_project eq '{intent['Linked_project']}'")
        
        if intent.get("importance"):
            filters.append(f"importance eq '{intent['importance']}'")
        
        # Note: theme is not a filterable field
        # if intent.get("theme"):
        #     filters.append(f"theme/any(t: t eq '{intent['theme']}')")
        
        return " and ".join(filters) if filters else None
    
    def get_answer(self, user_input, top_k=5, temperature=0.2):
        # Construire un filtre dynamique basé sur l'intention de la requête
        dynamic_filter = self.build_dynamic_filter(user_input)
        
        # Embedding de la question utilisateur
        embedding = generate_embedding(user_input)
        notes = list(search_notes_vector(embedding, filter_query=dynamic_filter, top=top_k))

        # Enrichir le contexte avec tous les champs retrievable
        context = "\n\n---\n\n".join([self.format_note_context(note) for note in notes])

        # Construction du prompt enrichi
        system_prompt = (
            "Tu réponds à l'utilisateur en te basant UNIQUEMENT et EXCLUSIVEMENT sur les notes suivantes. "
            "Chaque note contient plusieurs champs utiles pour répondre précisément. "
            "Tu ne dois JAMAIS inventer d'informations ou faire des suppositions qui ne sont pas explicitement mentionnées dans les notes. "
            "Si la réponse ne figure pas clairement dans ces notes, indique-le explicitement en disant: 'Je ne trouve pas d'information à ce sujet dans vos notes.' "
            "Ne fais jamais semblant de connaître une réponse si elle n'est pas dans les notes fournies.\n\n"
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
