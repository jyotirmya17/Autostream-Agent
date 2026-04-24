"""FAISS retriever setup for AutoStream."""

import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from app.rag.loader import load_kb

def get_retriever():
    """
    Initializes or loads the FAISS vector store and returns a retriever.
    
    Returns:
        VectorStoreRetriever: The configured retriever.
    """
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    kb_path = os.path.join(os.path.dirname(__file__), "..", "..", "knowledge_base", "autostream_kb.md")
    index_dir = os.path.join(os.path.dirname(__file__), "..", "..", "knowledge_base", "faiss_index")
    
    kb_path = os.path.abspath(kb_path)
    index_dir = os.path.abspath(index_dir)

    if os.path.exists(index_dir):
        # Load existing index
        vectorstore = FAISS.load_local(index_dir, embeddings, allow_dangerous_deserialization=True)
    else:
        # Create new index
        docs = load_kb(kb_path)
        if not docs:
            # Fallback if file not found
            from langchain_core.documents import Document
            docs = [Document(page_content="No knowledge base found.")]
        vectorstore = FAISS.from_documents(docs, embeddings)
        os.makedirs(index_dir, exist_ok=True)
        vectorstore.save_local(index_dir)
        
    return vectorstore.as_retriever(search_kwargs={"k": 2})
