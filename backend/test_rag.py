"""
RAG Pipeline Testing Script
===========================
This script tests the RAG (Retrieval-Augmented Generation) pipeline to verify:
1. Knowledge base is loaded correctly
2. FAISS vector database is initialized
3. Similarity search retrieves relevant documents
4. Embeddings are working with OpenAI API

Usage:
    python test_rag.py
"""

import sys
import os
from pathlib import Path

# Fix Windows console encoding for Unicode characters
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# Add backend directory to path so we can import modules
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv(backend_dir / '.env')

from core.rag_pipeline import rag_db


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_knowledge_base_exists():
    """Test 1: Check if knowledge_base.txt exists"""
    print_section("TEST 1: Knowledge Base File")

    # Knowledge base should be at project root
    project_root = backend_dir.parent
    kb_path = project_root / "knowledge_base.txt"

    if not kb_path.exists():
        print(f"❌ FAILED: knowledge_base.txt not found at {kb_path}")
        return False

    file_size = kb_path.stat().st_size
    with open(kb_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    print(f"✓ PASSED: knowledge_base.txt found")
    print(f"  Location: {kb_path}")
    print(f"  Size: {file_size:,} bytes")
    print(f"  Lines: {len(lines):,}")
    return True


def test_rag_database_initialized():
    """Test 2: Check if RAG database is initialized"""
    print_section("TEST 2: RAG Database Initialization")

    if rag_db is None:
        print("❌ FAILED: RAG database is None")
        print("  Possible causes:")
        print("  - knowledge_base.txt missing or empty")
        print("  - OpenAI API key not set")
        print("  - Error during FAISS initialization")
        return False

    print("✓ PASSED: RAG database initialized successfully")
    print(f"  Database type: {type(rag_db).__name__}")

    # Try to get docstore info
    try:
        docstore_size = len(rag_db.docstore._dict)
        print(f"  Documents in store: {docstore_size}")
    except:
        print("  Documents in store: (unable to determine)")

    return True


def test_similarity_search(theme, k=3):
    """Test 3: Perform similarity search for a given theme"""
    print_section(f"TEST 3: Similarity Search - '{theme}'")

    if rag_db is None:
        print("❌ SKIPPED: RAG database not initialized")
        return False

    try:
        results = rag_db.similarity_search(theme, k=k)

        if not results:
            print(f"⚠️  WARNING: No results found for theme '{theme}'")
            return False

        print(f"✓ PASSED: Retrieved {len(results)} documents")

        for i, doc in enumerate(results, 1):
            print(f"\n--- Document {i} ---")
            content = doc.page_content.strip()
            # Show first 300 characters
            preview = content[:300] + "..." if len(content) > 300 else content
            print(preview)
            print(f"\nLength: {len(content)} characters")

        return True

    except Exception as e:
        print(f"❌ FAILED: Error during similarity search")
        print(f"  Error: {str(e)}")
        return False


def test_similarity_search_with_scores(theme, k=3):
    """Test 4: Perform similarity search with relevance scores"""
    print_section(f"TEST 4: Similarity Search with Scores - '{theme}'")

    if rag_db is None:
        print("❌ SKIPPED: RAG database not initialized")
        return False

    try:
        results = rag_db.similarity_search_with_score(theme, k=k)

        if not results:
            print(f"⚠️  WARNING: No results found for theme '{theme}'")
            return False

        print(f"✓ PASSED: Retrieved {len(results)} documents with scores")

        for i, (doc, score) in enumerate(results, 1):
            print(f"\n--- Document {i} (Score: {score:.4f}) ---")
            content = doc.page_content.strip()
            # Show first 200 characters
            preview = content[:200] + "..." if len(content) > 200 else content
            print(preview)

        print("\nNote: Lower scores = higher similarity (L2 distance)")
        return True

    except Exception as e:
        print(f"❌ FAILED: Error during similarity search with scores")
        print(f"  Error: {str(e)}")
        return False


def test_multiple_themes():
    """Test 5: Test retrieval across multiple themes"""
    print_section("TEST 5: Multiple Theme Testing")

    if rag_db is None:
        print("❌ SKIPPED: RAG database not initialized")
        return False

    themes = [
        "High Fantasy",
        "Cyberpunk",
        "Space Opera",
        "Post-Apocalyptic",
        "Horror",
        "Mystery Detective"
    ]

    results_summary = []

    for theme in themes:
        try:
            docs = rag_db.similarity_search(theme, k=1)
            if docs:
                preview = docs[0].page_content[:80].strip()
                results_summary.append((theme, "✓", preview))
            else:
                results_summary.append((theme, "⚠️", "No results"))
        except Exception as e:
            results_summary.append((theme, "❌", str(e)[:50]))

    print("\nTheme Retrieval Summary:")
    print("-" * 70)
    for theme, status, preview in results_summary:
        print(f"{status} {theme:20} → {preview}...")

    success_count = sum(1 for _, status, _ in results_summary if status == "✓")
    print(f"\nSuccessful retrievals: {success_count}/{len(themes)}")

    return success_count > 0


def test_openai_api_key():
    """Test 6: Check if OpenAI API key is configured"""
    print_section("TEST 6: OpenAI API Key Configuration")

    # Check environment variables
    api_key = os.getenv("OPENAI_API_KEY")
    choreo_key = os.getenv("CHOREO_OPENAI_CONNECTION_OPENAI_API_KEY")

    if api_key:
        masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
        print(f"✓ OPENAI_API_KEY found: {masked_key}")
        return True
    elif choreo_key:
        masked_key = choreo_key[:8] + "..." + choreo_key[-4:] if len(choreo_key) > 12 else "***"
        print(f"✓ CHOREO_OPENAI_CONNECTION_OPENAI_API_KEY found: {masked_key}")
        return True
    else:
        print("⚠️  WARNING: No OpenAI API key found in environment")
        print("  Expected environment variables:")
        print("  - OPENAI_API_KEY")
        print("  - CHOREO_OPENAI_CONNECTION_OPENAI_API_KEY")
        return False


def run_all_tests():
    """Run all RAG tests"""
    print("\n")
    print("+" + "=" * 68 + "+")
    print("|" + " " * 18 + "RAG PIPELINE TEST SUITE" + " " * 27 + "|")
    print("+" + "=" * 68 + "+")

    tests = [
        ("Knowledge Base File", test_knowledge_base_exists),
        ("RAG Database Initialization", test_rag_database_initialized),
        ("OpenAI API Key", test_openai_api_key),
        ("Similarity Search (High Fantasy)", lambda: test_similarity_search("High Fantasy", k=3)),
        ("Similarity Search with Scores (Cyberpunk)", lambda: test_similarity_search_with_scores("Cyberpunk", k=3)),
        ("Multiple Themes", test_multiple_themes),
    ]

    results = []

    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed))
        except Exception as e:
            print(f"\n❌ EXCEPTION in {test_name}: {str(e)}")
            results.append((test_name, False))

    # Summary
    print_section("TEST SUMMARY")

    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)

    for test_name, passed in results:
        status = "✓ PASSED" if passed else "❌ FAILED"
        print(f"{status:12} {test_name}")

    print("\n" + "-" * 70)
    print(f"Results: {passed_count}/{total_count} tests passed")

    if passed_count == total_count:
        print("\n*** All tests passed! RAG pipeline is working correctly. ***")
    elif passed_count > 0:
        print(f"\n*** WARNING: {total_count - passed_count} test(s) failed. Check the output above. ***")
    else:
        print("\n*** ERROR: All tests failed. RAG pipeline is not working. ***")

    print("=" * 70 + "\n")

    return passed_count == total_count


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
