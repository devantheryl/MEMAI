"""
Test script for the simple note processor.
"""

import json
from note_processing.simple_processor import SimpleNoteProcessor

def test_simple_processor():
    """
    Test the simple note processor with sample notes.
    """
    processor = SimpleNoteProcessor()
    
    # Test cases
    test_notes = [
        # Todo note
        """
        Préparer la présentation pour la réunion de lundi prochain avec l'équipe marketing.
        Ne pas oublier d'inclure les chiffres de vente du dernier trimestre.
        Deadline: 15 avril 2024.
        """,
        
        # Meeting note
        """
        Compte-rendu de la réunion avec Alice et Bob du 25 mars concernant le projet X.
        Points discutés:
        - Avancement du développement: 75% complété
        - Problèmes avec l'intégration API
        - Prochaine démo prévue pour le 10 avril
        
        Actions à suivre:
        1. Bob doit finaliser la documentation
        2. Alice va contacter le fournisseur pour résoudre le problème d'API
        """,
        
        # Tech watch note
        """
        Veille technologique: Nouveautés dans Azure OpenAI
        
        Microsoft a annoncé de nouvelles fonctionnalités pour Azure OpenAI:
        - Support de GPT-4o
        - Améliorations des embeddings
        - Réduction des coûts pour les grands volumes
        
        À explorer pour notre projet d'IA.
        """
    ]
    
    # Process each test note
    for i, note in enumerate(test_notes):
        print(f"\n--- Test note {i+1} ---")
        print(f"Content: {note[:100]}...")
        
        # Process the note
        document, summary, extracted_data = processor(note)
        
        # Print results
        print("\nClassification Summary:")
        print(summary)
        
        print("\nRaw Extracted Data:")
        print(json.dumps(extracted_data, indent=2, default=str))
        
        print("\nProcessed Document:")
        # Print a cleaner version of the document without the embedding
        doc_for_display = {k: v for k, v in document.items() if k != 'embedding'}
        print(json.dumps(doc_for_display, indent=2, default=str))
        
        print("\n" + "-" * 50)

if __name__ == "__main__":
    test_simple_processor()
