# app.py
import streamlit as st

st.set_page_config(page_title="MemAI", layout="wide")

st.title("📔 Bienvenue dans MemAI")

st.markdown("""
Cette application vous permet d'insérer vos notes personnelles ou professionnelles et de discuter avec elles grâce à l'intelligence artificielle.

- **[Insérer une note](./Inserer_une_note)**
- **[Chat avec notes](./Chat_avec_notes)**

👈 Utilisez la barre latérale pour naviguer.
""")
