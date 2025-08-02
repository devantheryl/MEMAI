"""
Prefect flows for note processing and classification.
"""

import json
import datetime
from typing import Dict, List, Tuple, Any, Optional

from prefect import flow, task
from pydantic import ValidationError

from config import (
    AZURE_OPENAI_API_BASE,
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_COMPLETIONS_DEPLOYMENT_NAME,
    AZURE_OPENAI_COMPLETIONS_API_VERSION,
)
from azure_openai import generate_embedding, generate_chat_completion
from .schemas import NoteFields, ClassificationSummary
from .prompts import get_note_extraction_prompt


@task(name="extract_note_fields")
def extract_note_fields(content: str) -> Dict[str, Any]:
    """
    Extract fields from note content using Azure OpenAI.
    """
    messages = [
        {"role": "system", "content": get_note_extraction_prompt()},
        {"role": "user", "content": content}
    ]
    
    response = generate_chat_completion(
        messages=messages,
        temperature=0.1,
        response_format={"type": "json_object"}
    )
    
    try:
        extracted_data = json.loads(response)
        return extracted_data
    except json.JSONDecodeError:
        # Fallback in case the response is not valid JSON
        return {"content": content}


@task(name="validate_note_fields")
def validate_note_fields(extracted_data: Dict[str, Any], content: str) -> NoteFields:
    """
    Validate extracted fields using Pydantic schema.
    """
    # Always include the original content
    if "content" not in extracted_data:
        extracted_data["content"] = content
        
    try:
        validated_data = NoteFields(**extracted_data)
        return validated_data
    except ValidationError as e:
        # Log validation errors but continue with what we have
        print(f"Validation error: {e}")
        return NoteFields(content=content)


@task(name="prepare_note_for_index")
def prepare_note_for_index(
    content: str, 
    fields: NoteFields, 
    embedding: List[float]
) -> Dict[str, Any]:
    """
    Prepare note for indexing in Azure Search.
    """
    now = datetime.datetime.utcnow().replace(tzinfo=datetime.timezone.utc)
    
    # Base document with required fields
    document = {
        "id": f"note-{int(now.timestamp())}",
        "actif": True,
        "content": content,
        "created_at": now.isoformat(),
        "last_modified": now.isoformat(),
        "embedding": embedding,
    }
    
    # Add optional fields if they exist
    if fields.note_type:
        document["note_type"] = fields.note_type
    if fields.theme:
        document["theme"] = fields.theme
    if fields.tags:
        document["tags"] = fields.tags
    if fields.source:
        document["source"] = fields.source
    if fields.importance:
        document["importance"] = fields.importance
    if fields.linked_project:
        document["linked_project"] = fields.linked_project
    if fields.title:
        document["title"] = fields.title
    if fields.people:
        document["people"] = fields.people
    if fields.due_date:
        document["due_date"] = fields.due_date.replace(tzinfo=datetime.timezone.utc).isoformat()
    
    return document


@task(name="create_classification_summary")
def create_classification_summary(fields: NoteFields) -> str:
    """
    Create a human-readable summary of the note classification.
    """
    summary_parts = []
    
    # Note type
    if fields.note_type:
        summary_parts.append(f"📌 Type: {fields.note_type}")
    
    # Title
    if fields.title:
        summary_parts.append(f"📝 Titre: {fields.title}")
    
    # Tags
    if fields.tags:
        tags_str = ", ".join([f"#{tag}" for tag in fields.tags])
        summary_parts.append(f"🏷️ Tags: {tags_str}")
    
    # Importance
    if fields.importance:
        importance_emoji = {
            "faible": "🟢",
            "moyenne": "🟡",
            "haute": "🔴"
        }.get(fields.importance, "⚪")
        summary_parts.append(f"{importance_emoji} Importance: {fields.importance}")
    
    # Due date
    if fields.due_date:
        formatted_date = fields.due_date.strftime("%d/%m/%Y")
        summary_parts.append(f"📅 Échéance: {formatted_date}")
    
    # People
    if fields.people:
        people_str = ", ".join(fields.people)
        summary_parts.append(f"👥 Personnes: {people_str}")
    
    # Theme
    if fields.theme:
        theme_str = ", ".join(fields.theme)
        summary_parts.append(f"🔍 Thème: {theme_str}")
    
    # Project
    if fields.linked_project:
        summary_parts.append(f"📂 Projet: {fields.linked_project}")
    
    # Source
    if fields.source:
        summary_parts.append(f"📤 Source: {fields.source}")
    
    return "\n".join(summary_parts)


@flow(name="process_note")
class NoteProcessingFlow:
    """
    Prefect flow for processing and classifying notes.
    """
    
    def __call__(self, content: str) -> Tuple[Dict[str, Any], str, Dict[str, Any]]:
        """
        Process a note and return the document for indexing, a summary, and the raw extracted data.
        
        Args:
            content: The note content
            
        Returns:
            Tuple containing:
            - document: The prepared document for indexing
            - summary: A human-readable summary of the classification
            - extracted_data: The raw data extracted from the note
        """
        # Extract fields from note content
        extracted_data = extract_note_fields(content)
        
        # Validate fields
        validated_fields = validate_note_fields(extracted_data, content)
        
        # Generate embedding for search
        embedding = generate_embedding(content)
        
        # Prepare document for indexing
        document = prepare_note_for_index(content, validated_fields, embedding)
        
        # Create summary for UI
        summary = create_classification_summary(validated_fields)
        
        return document, summary, extracted_data
