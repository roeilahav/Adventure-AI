import os
from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import CharacterTextSplitter


def create_rag_pipeline():
    # Look for knowledge_base.txt in project root (parent of backend/)
    project_root = Path(__file__).parent.parent.parent
    kb_path = project_root / "knowledge_base.txt"

    if not kb_path.exists():
        return None

    loader = TextLoader(str(kb_path))
    documents = loader.load()
    text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
    docs = text_splitter.split_documents(documents)
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    db = FAISS.from_documents(docs, embeddings)
    return db

rag_db = create_rag_pipeline()