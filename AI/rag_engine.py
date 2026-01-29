"""
RAG Engine - Handles document loading, embedding, and retrieval
"""
from langchain_community.document_loaders import PyMuPDFLoader, TextLoader
from langchain_community.document_loaders import Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from typing import List, Dict, Any
import os

from .config import ai_config


class RAGEngine:
    """RAG Engine for document processing and retrieval"""
    
    def __init__(self):
        """Initialize RAG engine with embeddings and vector store"""
        self.embeddings = HuggingFaceEmbeddings(
            model_name=ai_config.EMBEDDING_MODEL
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=ai_config.CHUNK_SIZE,
            chunk_overlap=ai_config.CHUNK_OVERLAP,
            separators=["\n\n", "\n", " ", ""]
        )
        
        self.vector_store = None
        
        self._init_llm()
    
    def _init_llm(self):
        """Initialize LLM based on provider configuration"""
        provider = ai_config.LLM_PROVIDER.lower()
        
        if provider == "huggingface":
            try:
                from langchain_openai import ChatOpenAI
                
                if not ai_config.HUGGINGFACE_API_KEY:
                    raise ValueError("HUGGINGFACE_API_KEY not set in environment")
                
                # Use OpenAI-compatible client with HuggingFace API
                self.llm = ChatOpenAI(
                    base_url="https://api-inference.huggingface.co/v1/",
                    api_key=ai_config.HUGGINGFACE_API_KEY,
                    model=ai_config.HUGGINGFACE_MODEL,
                    temperature=ai_config.TEMPERATURE,
                    max_tokens=ai_config.MAX_TOKENS,
                    top_p=ai_config.TOP_P
                )
                print(f"✅ Using HuggingFace: {ai_config.HUGGINGFACE_MODEL}")
                
            except ImportError:
                raise ImportError(
                    "HuggingFace requires: pip install langchain-openai"
                )
        
        else:
            # Ollama provider (default)
            self.llm = OllamaLLM(
                base_url=ai_config.OLLAMA_BASE_URL,
                model=ai_config.OLLAMA_MODEL,
                temperature=ai_config.TEMPERATURE
            )
            print(f"✅ Using Ollama: {ai_config.OLLAMA_MODEL}")
    
    def load_document(self, file_path: str) -> List[Any]:
        """Load document based on file type"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Determine loader based on file extension
        if file_path.endswith('.pdf'):
            loader = PyMuPDFLoader(file_path)
        elif file_path.endswith('.docx'):
            loader = Docx2txtLoader(file_path)
        elif file_path.endswith('.txt'):
            loader = TextLoader(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_path}")
        
        return loader.load()
    
    def process_documents(self, documents: List[Any]) -> List[Any]:
        """Split documents into chunks"""
        return self.text_splitter.split_documents(documents)
    
    def create_vector_store(self, documents: List[Any]) -> Chroma:
        """Create vector store from documents"""
        self.vector_store = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            collection_name=ai_config.CHROMA_COLLECTION_NAME,
            persist_directory=ai_config.CHROMA_PERSIST_DIR
        )
        return self.vector_store
    
    def retrieve(self, query: str, k: int = None) -> List[Any]:
        """Retrieve relevant documents for a query"""
        if not self.vector_store:
            raise ValueError("Vector store not initialized. Call create_vector_store first.")
        
        k = k or ai_config.TOP_K_RETRIEVAL
        retriever = self.vector_store.as_retriever(search_kwargs={"k": k})
        return retriever.invoke(query)
    
    def generate_response(self, prompt: str) -> str:
        """Generate response using LLM"""
        response = self.llm.invoke(prompt)
        
        # Handle different response types
        if hasattr(response, 'content'):
            return response.content
        return str(response)
    
    def rag_query(self, query: str, context_docs: List[Any] = None) -> str:
        """Perform RAG query with context"""
        if context_docs is None and self.vector_store:
            context_docs = self.retrieve(query)
        
        context = "\n\n".join([doc.page_content for doc in context_docs]) if context_docs else ""
        
        # Build prompt
        prompt = f"""Context:
{context}

Question: {query}

Answer based on the context provided above:"""
        
        return self.generate_response(prompt)
