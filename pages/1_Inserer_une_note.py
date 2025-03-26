# pages/1_Inserer_une_note.py
import streamlit as st
import datetime
from azure_openai import generate_embedding
from azure_search import upload_note

st.title("📝 Insérer une nouvelle note")

with st.form("note_form"):
    title = st.text_input("Titre (facultatif)")
    content = st.text_area("Contenu (obligatoire)")
    created_date = st.date_input("Date de création", datetime.date.today())
    due_date = st.date_input("Date butoir (facultatif)", None)
    priority = st.selectbox("Priorité", ["", "faible", "moyenne", "haute"])
    theme = st.text_input("Thème (facultatif)")
    tags = st.text_input("Tags (séparés par virgules)", "")
    people = st.text_input("Personnes concernées (séparées par virgules)", "")
    source = st.text_input("Source (email, réunion, etc.)", "")
    location = st.text_input("Lieu (facultatif)", "")
    image_url = st.text_input("URL Image (facultatif)", "")
    attachments = st.text_input("Attachments URLs (séparées par virgules)", "")

    submit = st.form_submit_button("Insérer la note")

if submit and content.strip():
    embedding = generate_embedding(content)

    note = {
        "id": f"note-{int(datetime.datetime.utcnow().timestamp())}",
        "actif": True,
        "content": content,
        "created_at": datetime.datetime.combine(created_date, datetime.datetime.min.time()).replace(tzinfo=datetime.timezone.utc).isoformat(),
        "last_modified": datetime.datetime.utcnow().replace(tzinfo=datetime.timezone.utc).isoformat(),
        "embedding": embedding if isinstance(embedding, list) else [],  # protection supplémentaire
        "tags": [t.strip() for t in tags.split(",") if t.strip()] if tags.strip() else [],
        "people": [p.strip() for p in people.split(",") if p.strip()] if people.strip() else [],
        "attachments": [a.strip() for a in attachments.split(",") if a.strip()] if attachments.strip() else [],
    }

    # Champs facultatifs (uniquement s'ils sont remplis)
    if title.strip():
        note["title"] = title
    if theme.strip():
        note["theme"] = theme
    if source.strip():
        note["source"] = source
    if location.strip():
        note["location"] = location
    if image_url.strip():
        note["image_url"] = image_url
    if due_date:
        note["due_date"] = datetime.datetime.combine(due_date, datetime.datetime.min.time()).replace(tzinfo=datetime.timezone.utc).isoformat()
    if priority.strip():
        note["importance"] = priority

    upload_note(note)
    st.success("✅ Note insérée avec succès!")
elif submit:
    st.error("⚠️ Le contenu de la note est obligatoire.")
