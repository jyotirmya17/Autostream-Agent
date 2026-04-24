"""Tests for RAG components."""

import os
from app.rag.loader import load_kb

def test_load_kb_file_not_found():
    """Test loader handles non-existent file safely."""
    docs = load_kb("non_existent_file.md")
    assert docs == []

def test_load_kb_valid():
    """Test loader parses markdown file correctly."""
    kb_path = os.path.join(os.path.dirname(__file__), "..", "knowledge_base", "autostream_kb.md")
    if os.path.exists(kb_path):
        docs = load_kb(kb_path)
        assert len(docs) > 0
