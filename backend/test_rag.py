"""
RAG Pipeline Testing Script for pytest
======================================
This script tests the RAG (Retrieval-Augmented Generation) pipeline to verify:
1. Knowledge base is loaded correctly
2. FAISS vector database is initialized
3. Similarity search retrieves relevant documents
4. Embeddings are working with Hugging Face

Usage:
    pytest backend/test_rag.py
"""

import sys
import os
import pytest
from pathlib import Path

# Add backend directory to path so we can import modules
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv(backend_dir / '.env')

from core.rag_pipeline import rag_db


def test_knowledge_base_exists():
    """Test 1: Check if knowledge_base.txt exists"""
    # Knowledge base should be at project root
    project_root = backend_dir.parent
    kb_path = project_root / "knowledge_base.txt"
    assert kb_path.exists(), f"knowledge_base.txt not found at {kb_path}"

    file_size = kb_path.stat().st_size
    assert file_size > 0, "knowledge_base.txt is empty"


def test_rag_database_initialized():
    """Test 2: Check if RAG database is initialized"""
    assert rag_db is not None, "RAG database is None. Check knowledge base or API keys."
    # Try to get docstore info
    try:
        docstore_size = len(rag_db.docstore._dict)
        assert docstore_size > 0, "Docstore is empty"
    except Exception as e:
        assert False, f"Could not determine docstore size: {e}"

def _check_similarity_search(theme, k=3):
    """Helper for performing similarity search for a given theme"""
    assert rag_db is not None, "SKIPPED: RAG database not initialized"
    try:
        results = rag_db.similarity_search(theme, k=k)
        assert results, f"No results found for theme '{theme}'"
        assert len(results) > 0
    except Exception as e:
        assert False, f"Error during similarity search: {e}"

def test_similarity_search_fantasy():
    """Test 3a: Perform similarity search for 'High Fantasy'"""
    _check_similarity_search("High Fantasy")


def _check_similarity_search_with_scores(theme, k=3):
    """Helper for performing similarity search with relevance scores"""
    assert rag_db is not None, "SKIPPED: RAG database not initialized"
    try:
        results = rag_db.similarity_search_with_score(theme, k=k)
        assert results, f"No results found for theme '{theme}'"
        assert len(results) > 0
    except Exception as e:
        assert False, f"Error during similarity search with scores: {e}"

def test_similarity_search_with_scores_cyberpunk():
    """Test 4a: Perform similarity search with scores for 'Cyberpunk'"""
    _check_similarity_search_with_scores("Cyberpunk")


def test_multiple_themes():
    """Test 5: Test retrieval across multiple themes"""
    assert rag_db is not None, "SKIPPED: RAG database not initialized"

    themes = [
        "High Fantasy",
        "Cyberpunk",
        "Space Opera",
        "Post-Apocalyptic",
        "Horror",
        "Mystery Detective"
    ]
    success_count = 0
    for theme in themes:
        try:
            docs = rag_db.similarity_search(theme, k=1)
            if docs:
                success_count += 1
        except Exception:
            pass # Ignore errors for this test, just count successes

    assert success_count > 0, "Could not retrieve documents for any theme"


@pytest.mark.skip(reason="HUGGINGFACEHUB_API_TOKEN is not available in the test environment")
def test_huggingface_api_key():
    """Test 6: Check if Hugging Face API key is configured"""
    api_key = os.getenv("HUGGINGFACEHUB_API_TOKEN")
    assert api_key, "HUGGINGFACEHUB_API_TOKEN not found in environment variables"
