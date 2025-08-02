# pages/2_Chat_avec_notes.py (version finale avec reset)
import streamlit as st
import datetime
from chat_memory import ChatMemory

st.title("💬 Chat avec tes notes !")

# Initialisation de la mémoire de chat dans la session
if "chat_memory" not in st.session_state:
    st.session_state.chat_memory = ChatMemory()

# Bouton pour réinitialiser le chat
if st.sidebar.button("🗑️ Réinitialiser le chat"):
    st.session_state.chat_memory = ChatMemory()
    st.sidebar.success("Le chat a été réinitialisé !")
    st.rerun()

# Sidebar - filtres
st.sidebar.header("🔍 Filtres avancés")
actif_filter = st.sidebar.checkbox("Notes actives uniquement", True)
theme_filter = st.sidebar.text_input("Thème (facultatif)")
priority_filter = st.sidebar.selectbox("Priorité", ["Toutes", "faible", "moyenne", "haute"])
date_start = st.sidebar.date_input("Depuis", datetime.date.today() - datetime.timedelta(days=30))
date_end = st.sidebar.date_input("Jusqu'au", datetime.date.today())

# Génération filtre
filters = []
if actif_filter:
    filters.append("actif eq true")
# Note: theme is not a filterable field
# if theme_filter.strip():
#     filters.append(f"theme eq '{theme_filter}'")
if priority_filter != "Toutes":
    filters.append(f"importance eq '{priority_filter}'")
if date_start:
    start_iso = datetime.datetime.combine(date_start, datetime.datetime.min.time()).replace(tzinfo=datetime.timezone.utc).isoformat()
    filters.append(f"created_at ge {start_iso}")
if date_end:
    end_iso = datetime.datetime.combine(date_end, datetime.datetime.max.time()).replace(tzinfo=datetime.timezone.utc).isoformat()
    filters.append(f"created_at le {end_iso}")

filter_query = " and ".join(filters) if filters else None
st.session_state.chat_memory.filter_query = filter_query

# Affichage des filtres dynamiques
if "last_dynamic_filter" in st.session_state:
    with st.sidebar.expander("🔍 Filtres dynamiques détectés", expanded=True):
        st.info(st.session_state.last_dynamic_filter)

# Affichage de l'historique du chat
for msg in st.session_state.chat_memory.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input utilisateur
if prompt := st.chat_input("Pose ta question ici..."):
    st.session_state.chat_memory.add_user_message(prompt)
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.spinner("Analyse de la requête et recherche dans les notes..."):
        # Obtenir le filtre dynamique pour l'afficher
        dynamic_filter = st.session_state.chat_memory.build_dynamic_filter(prompt)
        if dynamic_filter:
            st.session_state.last_dynamic_filter = f"Filtres appliqués: {dynamic_filter}"
        else:
            st.session_state.last_dynamic_filter = "Aucun filtre spécifique détecté"
            
        completion, notes = st.session_state.chat_memory.get_answer(prompt)

    st.session_state.chat_memory.add_assistant_message(completion)

    with st.chat_message("assistant"):
        st.markdown(completion)
        if notes:
            with st.expander("🔗 Voir les notes sources complètes"):
                for note in notes:
                    st.markdown(st.session_state.chat_memory.format_note_context(note))
                    st.write("---")
