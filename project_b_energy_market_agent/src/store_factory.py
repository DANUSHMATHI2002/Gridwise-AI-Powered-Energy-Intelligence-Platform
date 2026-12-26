import os
from src.store import EvidenceStore

def get_store():
    backend=os.getenv('RETRIEVAL_BACKEND','fts').lower()
    if backend in {'chroma','semantic'}:
        from src.vector_store import SemanticEvidenceStore
        return SemanticEvidenceStore()
    return EvidenceStore()
