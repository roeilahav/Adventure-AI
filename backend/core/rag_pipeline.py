import os
from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import CharacterTextSplitter
from core.config import settings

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
    embeddings = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
    db = FAISS.from_documents(docs, embeddings)
    return db

rag_db = create_rag_pipeline()