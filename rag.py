import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings # FREE

KB_PATH = "data/debales_kb.txt"
INDEX_PATH = "data/faiss_index"

def _build_or_load_index():
    # Free embeddings model (aapke computer par chalega)
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    if os.path.exists(INDEX_PATH):
        return FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)

    loader = TextLoader(KB_PATH, encoding="utf-8")
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    
    vectorstore = FAISS.from_documents(chunks, embeddings)
    vectorstore.save_local(INDEX_PATH)
    return vectorstore

def retrieve(query: str):
    store = _build_or_load_index()
    docs = store.similarity_search(query, k=3)
    return "\n\n".join(d.page_content for d in docs)