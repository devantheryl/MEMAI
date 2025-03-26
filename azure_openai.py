# azure_openai.py
from openai import AzureOpenAI
from config import (
    AZURE_OPENAI_API_BASE,
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME,
    AZURE_OPENAI_EMBEDDING_API_VERSION,
    AZURE_OPENAI_COMPLETIONS_DEPLOYMENT_NAME,
    AZURE_OPENAI_COMPLETIONS_API_VERSION,
)

# Initialisation du client Azure OpenAI
azure_openai_client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    api_version=AZURE_OPENAI_EMBEDDING_API_VERSION,  # Version d'API par défaut pour embeddings
    azure_endpoint=AZURE_OPENAI_API_BASE
)

def generate_embedding(text: str) -> list:
    """
    Génère un embedding pour le texte donné.
    """
    response = azure_openai_client.embeddings.create(
        input=text,
        model=AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME
    )
    return response.data[0].embedding

def generate_chat_completion(messages: list, **kwargs) -> dict:
    """
    Génère une réponse de chat en utilisant le modèle GPT-4o.
    """
    response = azure_openai_client.chat.completions.create(
        model=AZURE_OPENAI_COMPLETIONS_DEPLOYMENT_NAME,
        messages=messages,
        **kwargs
    )
    return response.choices[0].message.content
