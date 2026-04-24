"""Loader for AutoStream knowledge base."""

import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

def load_kb(file_path: str) -> list[Document]:
    """
    Loads and splits the knowledge base document.
    
    Args:
        file_path: Path to the markdown file.
        
    Returns:
        list[Document]: List of document chunks.
    """
    if not os.path.exists(file_path):
        return []
        
    loader = TextLoader(file_path, encoding='utf-8')
    docs = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=200,
        chunk_overlap=20,
        separators=["\n\n", "\n", " ", ""]
    )
    
    return text_splitter.split_documents(docs)
