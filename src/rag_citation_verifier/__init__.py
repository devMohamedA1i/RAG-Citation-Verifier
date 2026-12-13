"""Numeric citation verification for RAG answers."""

from .core import CitationCheck, broken_references, verify_answer

__version__ = "0.1.0"
__all__ = ["CitationCheck", "broken_references", "verify_answer"]
