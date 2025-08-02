# azure_search.py
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from config import AZURE_SEARCH_ENDPOINT, AZURE_SEARCH_INDEX_NAME, AZURE_SEARCH_API_KEY

client = SearchClient(AZURE_SEARCH_ENDPOINT, AZURE_SEARCH_INDEX_NAME, AzureKeyCredential(AZURE_SEARCH_API_KEY))

def upload_note(note: dict):
    """
    Insère une note (document) dans l’index Azure Search.
    """
    result = client.upload_documents(documents=[note])
    return result

def search_notes(query: str, filter_query: str = None, order_by: str = None, top: int = 10):
    """
    Recherche textuelle classique avec filtrage et tri.
    """
    results = client.search(
        search_text=query,
        filter=filter_query,
        order_by=order_by,
        top=top
    )
    return results

def delete_note(note_id: str):
    """
    Supprime une note de l'index Azure Search par son ID.
    """
    result = client.delete_documents(documents=[{"id": note_id}])
    return result

def get_all_notes(filter_query: str = None, order_by: str = "created_at desc", top: int = 100):
    """
    Récupère toutes les notes de l'index avec filtrage et tri.
    """
    results = client.search(
        search_text="*",
        filter=filter_query,
        order_by=order_by,
        top=top
    )
    return results

def search_notes_vector(query_embedding: list, filter_query: str = None, top: int = 5):
    """
    Recherche vectorielle avec Azure Cognitive Search.
    """
    from azure.search.documents.models import VectorizedQuery

    vector_query = VectorizedQuery(
        vector=query_embedding,
        k=top,
        fields="embedding"  # Nom exact du champ embedding dans ton index
    )

    results = client.search(
        search_text=None,
        vector_queries=[vector_query],
        filter=filter_query,
        top=top
    )
    return results
