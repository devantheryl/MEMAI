"""
Pydantic schemas for note processing and validation.
"""

from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field, validator


class NoteFields(BaseModel):
    """
    Schema for validating extracted note fields.
    """
    theme: Optional[List[str]] = Field(default_factory=list)
    tags: Optional[List[str]] = Field(default_factory=list)
    content: Optional[str] = None
    source: Optional[str] = None
    importance: Optional[str] = Field(None, pattern="^(faible|moyenne|haute)$")
    linked_project: Optional[str] = None
    title: Optional[str] = None
    people: Optional[List[str]] = Field(default_factory=list)
    due_date: Optional[datetime] = None
    # Note: note_type is now included in the theme field

    @validator('due_date', pre=True)
    def parse_due_date(cls, value):
        """
        Validate and parse due_date string to datetime object.
        """
        if not value:
            return None
        
        if isinstance(value, datetime):
            return value
            
        try:
            return datetime.fromisoformat(value.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            raise ValueError(f"Format de date invalide: {value}. Utilisez le format ISO 8601.")

    @validator('importance')
    def validate_importance(cls, value):
        """
        Validate importance value.
        """
        if not value:
            return None
            
        valid_values = ["faible", "moyenne", "haute"]
        if value.lower() not in valid_values:
            raise ValueError(f"Importance invalide: {value}. Valeurs acceptées: {', '.join(valid_values)}")
        return value.lower()

    # Note: note_type validation is now handled through theme validation


class ClassificationSummary(BaseModel):
    """
    Schema for the classification summary shown to the user.
    """
    theme: List[str] = Field(default_factory=list)
    title: str
    tags: List[str]
    importance: Optional[str] = None
    due_date: Optional[datetime] = None
    people: List[str] = Field(default_factory=list)
