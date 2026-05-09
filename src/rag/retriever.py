from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
import os
from pathlib import Path

# Configuración
DATA_PATH = "data"
CHROMA_PATH = "chroma_db"

def inicializar_rag():
    """Carga documentos, hace chunking y crea el vector store"""
    
    print("📚 Cargando documentos PDF desde la carpeta 'data/'...")
    
    # Cargar todos los PDFs
    loader = PyPDFDirectoryLoader(DATA_PATH)
    documents = loader.load()
    
    if len(documents) == 0:
        print("⚠️ No se encontraron documentos PDF en la carpeta data/")
        return None
    
    print(f"✅ Se cargaron {len(documents)} documentos PDF")
    
    # Dividir en chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        length_function=len
    )
    splits = text_splitter.split_documents(documents)
    
    print(f"✅ Se crearon {len(splits)} chunks de texto")
    
    # Crear embeddings y vector store
    embeddings = OllamaEmbeddings(model="nomic-embed-text:latest")
    
    vectorstore = Chroma.from_documents(
        documents=splits,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )
    
    print(f"✅ Vector Store creado exitosamente con {len(splits)} chunks")
    return vectorstore.as_retriever(search_kwargs={"k": 6})


# Retriever global
retriever = None

def get_retriever():
    global retriever
    if retriever is None:
        retriever = inicializar_rag()
    return retriever


# Función para buscar contexto
def buscar_contexto(pregunta: str, k: int = 6):
    ret = get_retriever()
    if ret is None:
        return []
    return ret.get_relevant_documents(pregunta)