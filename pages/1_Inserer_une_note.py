# pages/1_Inserer_une_note.py
import streamlit as st
import datetime
from azure_openai import generate_embedding
from azure_search import upload_note
from note_processing.simple_processor import SimpleNoteProcessor

# Initialize the note processor
note_processor = SimpleNoteProcessor()

st.title("📝 Insérer une nouvelle note")

with st.form("note_form"):
    content = st.text_area("Contenu de la note", height=200, 
                          placeholder="Entrez votre note ici. Le système extraira automatiquement les informations pertinentes...")
    created_date = st.date_input("Date de création", datetime.date.today())
    
    col1, col2 = st.columns(2)
    with col1:
        submit = st.form_submit_button("Analyser et insérer")
    with col2:
        advanced_mode = st.checkbox("Mode avancé", help="Afficher tous les champs pour modification manuelle")

# Afficher les champs avancés si demandé
if advanced_mode and 'document' in st.session_state:
    with st.expander("Modifier les champs extraits", expanded=True):
        doc = st.session_state.document
        
        st.text_input("Titre", value=doc.get("title", ""), key="edit_title")
        st.multiselect("Thèmes", options=doc.get("theme", []) + ["Ajouter..."], default=doc.get("theme", []), key="edit_theme")
        st.multiselect("Tags", options=doc.get("tags", []) + ["Ajouter..."], default=doc.get("tags", []), key="edit_tags")
        st.selectbox("Importance", options=["", "faible", "moyenne", "haute"], index=["", "faible", "moyenne", "haute"].index(doc.get("importance", "")), key="edit_importance")
        st.multiselect("Personnes", options=doc.get("people", []) + ["Ajouter..."], default=doc.get("people", []), key="edit_people")
        st.text_input("Projet lié", value=doc.get("linked_project", ""), key="edit_linked_project")
        st.text_input("Source", value=doc.get("source", ""), key="edit_source")
        
        if "due_date" in doc:
            due_date_str = doc["due_date"].split("T")[0]  # Extract YYYY-MM-DD part
            st.date_input("Date d'échéance", value=datetime.datetime.strptime(due_date_str, "%Y-%m-%d").date(), key="edit_due_date")
        else:
            st.date_input("Date d'échéance", value=None, key="edit_due_date")
        
        update_btn = st.button("Mettre à jour et insérer")
        
        if update_btn:
            # Mettre à jour le document avec les valeurs modifiées
            doc["title"] = st.session_state.edit_title
            doc["theme"] = [t for t in st.session_state.edit_theme if t != "Ajouter..."]
            doc["tags"] = [t for t in st.session_state.edit_tags if t != "Ajouter..."]
            doc["importance"] = st.session_state.edit_importance
            doc["people"] = [p for p in st.session_state.edit_people if p != "Ajouter..."]
            doc["linked_project"] = st.session_state.edit_linked_project
            doc["source"] = st.session_state.edit_source
            
            if st.session_state.edit_due_date:
                doc["due_date"] = datetime.datetime.combine(st.session_state.edit_due_date, datetime.datetime.min.time()).replace(tzinfo=datetime.timezone.utc).isoformat()
            
            # Insérer la note mise à jour
            upload_note(doc)
            st.success("✅ Note mise à jour et insérée avec succès!")
            
            # Réinitialiser l'état
            del st.session_state.document
            st.rerun()

if submit and content.strip():
    # Process note with our NoteProcessingFlow
    document, summary, extracted_data = note_processor(content)
    
    # Show classification summary with animation
    with st.spinner("Classification de la note en cours..."):
        st.info(f"📋 Classification de la note :\n{summary}")
    
    # Set created_at based on form input
    document["created_at"] = datetime.datetime.combine(created_date, datetime.datetime.min.time()).replace(tzinfo=datetime.timezone.utc).isoformat()
    
    # Si mode avancé, stocker le document pour édition
    if advanced_mode:
        st.session_state.document = document
        st.rerun()
    else:
        # Upload to Azure Search
        upload_note(document)
        st.success("✅ Note insérée avec succès!")
elif submit:
    st.error("⚠️ Le contenu de la note est obligatoire.")
