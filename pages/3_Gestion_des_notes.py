# pages/3_Gestion_des_notes.py
import streamlit as st
import datetime
import pandas as pd
from azure_search import get_all_notes, delete_note

st.title("🗂️ Gestion des notes")

# Sidebar - filtres
st.sidebar.header("🔍 Filtres")
actif_filter = st.sidebar.checkbox("Notes actives uniquement", True)
note_type_filter = st.sidebar.selectbox(
    "Type de note", 
    ["Tous", "tâche", "événement", "projet", "décision", "réunion", "veille technologique", "idée", "documentation", "recette"]
)
theme_filter = st.sidebar.text_input("Thème (facultatif)")
priority_filter = st.sidebar.selectbox("Priorité", ["Toutes", "faible", "moyenne", "haute"])
date_start = st.sidebar.date_input("Depuis", datetime.date.today() - datetime.timedelta(days=30))
date_end = st.sidebar.date_input("Jusqu'au", datetime.date.today())

# Génération filtre
filters = []
if actif_filter:
    filters.append("actif eq true")
# Note: theme is not a filterable field
# if note_type_filter != "Tous":
#     filters.append(f"theme/any(t: t eq '{note_type_filter}')")
# if theme_filter.strip():
#     filters.append(f"theme/any(t: t eq '{theme_filter}')")
if priority_filter != "Toutes":
    filters.append(f"importance eq '{priority_filter}'")
if date_start:
    start_iso = datetime.datetime.combine(date_start, datetime.datetime.min.time()).replace(tzinfo=datetime.timezone.utc).isoformat()
    filters.append(f"created_at ge {start_iso}")
if date_end:
    end_iso = datetime.datetime.combine(date_end, datetime.datetime.max.time()).replace(tzinfo=datetime.timezone.utc).isoformat()
    filters.append(f"created_at le {end_iso}")

filter_query = " and ".join(filters) if filters else None

# Récupération des notes
with st.spinner("Chargement des notes..."):
    notes = list(get_all_notes(filter_query=filter_query))
    st.success(f"{len(notes)} notes trouvées")

if not notes:
    st.info("Aucune note ne correspond aux critères de filtrage.")
else:
    # Préparation des données pour l'affichage
    notes_data = []
    for note in notes:
        # Formatage des dates
        created_at = note.get("created_at", "")
        if created_at:
            try:
                created_at = datetime.datetime.fromisoformat(created_at.replace('Z', '+00:00')).strftime("%d/%m/%Y")
            except:
                pass
                
        due_date = note.get("due_date", "")
        if due_date:
            try:
                due_date = datetime.datetime.fromisoformat(due_date.replace('Z', '+00:00')).strftime("%d/%m/%Y")
            except:
                pass
        
        # Formatage des listes
        theme = ", ".join(note.get("theme", [])) if isinstance(note.get("theme", []), list) else note.get("theme", "")
        tags = ", ".join(note.get("tags", [])) if isinstance(note.get("tags", []), list) else note.get("tags", "")
        people = ", ".join(note.get("people", [])) if isinstance(note.get("people", []), list) else note.get("people", "")
        
        # Préparation du contenu tronqué
        content = note.get("content", "")
        content_short = content[:100] + "..." if len(content) > 100 else content
        
        notes_data.append({
            "ID": note.get("id", ""),
            "Titre": note.get("title", "Sans titre"),
            "Type": note.get("theme", [""])[0] if note.get("theme") and len(note.get("theme", [])) > 0 else "",
            "Contenu": content_short,
            "Thème": theme,
            "Tags": tags,
            "Priorité": note.get("importance", ""),
            "Personnes": people,
            "Créé le": created_at,
            "Échéance": due_date,
            "Projet": note.get("Linked_project", ""),
            "Source": note.get("source", "")
        })
    
    # Création du DataFrame
    df = pd.DataFrame(notes_data)
    
    # Affichage des notes avec pagination
    page_size = st.slider("Notes par page", min_value=5, max_value=50, value=10, step=5)
    total_pages = (len(notes_data) + page_size - 1) // page_size
    
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        page = st.number_input("Page", min_value=1, max_value=max(1, total_pages), value=1)
    
    start_idx = (page - 1) * page_size
    end_idx = min(start_idx + page_size, len(notes_data))
    
    st.write(f"Affichage des notes {start_idx + 1} à {end_idx} sur {len(notes_data)}")
    
    # Affichage du tableau
    st.dataframe(df.iloc[start_idx:end_idx], use_container_width=True)
    
    # Sélection et visualisation d'une note
    selected_note_id = st.selectbox("Sélectionner une note pour plus de détails", 
                                   options=[note["ID"] for note in notes_data],
                                   format_func=lambda x: next((note["Titre"] for note in notes_data if note["ID"] == x), x))
    
    if selected_note_id:
        selected_note = next((note for note in notes if note.get("id") == selected_note_id), None)
        
        if selected_note:
            with st.expander("Détails de la note", expanded=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.subheader(selected_note.get("title", "Sans titre"))
                    st.write(f"**Type:** {selected_note.get('theme', ['Non spécifié'])[0] if selected_note.get('theme') else 'Non spécifié'}")
                    st.write(f"**Contenu:**")
                    st.text_area("", value=selected_note.get("content", ""), height=200, disabled=True)
                    
                    if selected_note.get("theme"):
                        st.write(f"**Thème:** {', '.join(selected_note.get('theme', []))}")
                    if selected_note.get("tags"):
                        st.write(f"**Tags:** {', '.join(selected_note.get('tags', []))}")
                    if selected_note.get("people"):
                        st.write(f"**Personnes:** {', '.join(selected_note.get('people', []))}")
                
                with col2:
                    st.write(f"**Priorité:** {selected_note.get('importance', 'Non spécifiée')}")
                    st.write(f"**Projet:** {selected_note.get('Linked_project', 'Non spécifié')}")
                    st.write(f"**Source:** {selected_note.get('source', 'Non spécifiée')}")
                    
                    created_at = selected_note.get("created_at", "")
                    if created_at:
                        try:
                            created_at = datetime.datetime.fromisoformat(created_at.replace('Z', '+00:00')).strftime("%d/%m/%Y %H:%M")
                            st.write(f"**Créé le:** {created_at}")
                        except:
                            st.write(f"**Créé le:** {created_at}")
                    
                    due_date = selected_note.get("due_date", "")
                    if due_date:
                        try:
                            due_date = datetime.datetime.fromisoformat(due_date.replace('Z', '+00:00')).strftime("%d/%m/%Y %H:%M")
                            st.write(f"**Échéance:** {due_date}")
                        except:
                            st.write(f"**Échéance:** {due_date}")
                
                # Bouton de suppression
                if st.button("🗑️ Supprimer cette note", key=f"delete_{selected_note_id}"):
                    with st.spinner("Suppression en cours..."):
                        try:
                            result = delete_note(selected_note_id)
                            st.success(f"Note supprimée avec succès!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Erreur lors de la suppression: {str(e)}")
