import logging
import chromadb
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
from app.api.v1.schemas.schemas import DocumentCreate
from app.config import settings

logger = logging.getLogger(__name__)

class RAGService:
    """RAG service using ChromaDB for vector storage and retrieval"""
    
    def __init__(self):
        try:
            # Initialize ChromaDB client
            self.chroma_client = chromadb.PersistentClient(
                path=settings.chroma_persist_directory
            )
            
            # Get or create collection
            self.collection = self.chroma_client.get_or_create_collection(
                name=settings.chroma_collection_name
            )
            
            # Initialize embedding model (lazy loading)
            self.embedding_model = None
            
            logger.info("RAG Service initialized with ChromaDB")
        except Exception as e:
            logger.error(f"Failed to initialize RAG service: {e}")
            self.chroma_client = None
            self.collection = None
            self.embedding_model = None
            logger.warning("RAG service initialized in fallback mode")
    
    def _ensure_embedding_model(self):
        """Initialize the embedding model only when needed"""
        if self.embedding_model is None:
            try:
                logger.info("Loading embedding model...")
                self.embedding_model = SentenceTransformer(
                    'all-MiniLM-L6-v2'
                )
                logger.info("Embedding model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load embedding model: {e}")
                raise
    
    def add_documents(self, documents: List[DocumentCreate]) -> Dict[str, Any]:
        """Add documents to the knowledge base"""
        logger.info(f"Adding {len(documents)} documents to knowledge base")
        
        try:
            # Ensure embedding model is loaded
            self._ensure_embedding_model()
            
            # Prepare documents for ChromaDB
            doc_contents = []
            doc_metadatas = []
            doc_ids = []
            
            for i, doc in enumerate(documents):
                doc_contents.append(doc.content)
                doc_metadatas.append({
                    "title": doc.title,
                    "source": "user_upload"
                })
                doc_ids.append(f"doc_{i}_{hash(doc.content) % 10000}")
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(doc_contents).tolist()
            
            # Add to ChromaDB
            self.collection.add(
                documents=doc_contents,
                metadatas=doc_metadatas,
                ids=doc_ids,
                embeddings=embeddings
            )
            
            logger.info(f"Successfully added {len(documents)} documents")
            return {"status": "success", "message": f"Added {len(documents)} documents"}
            
        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            return {"status": "error", "message": str(e)}
    
    def search_documents(self, query: str, limit: int = 5) -> Dict[str, Any]:
        """Search for relevant documents"""
        logger.info(f"Searching for: {query}")
        
        try:
            # Ensure embedding model is loaded
            self._ensure_embedding_model()
            
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query]).tolist()[0]
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=limit
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    formatted_results.append({
                        "content": doc,
                        "title": results['metadatas'][0][i]['title'],
                        "source": results['metadatas'][0][i]['source'],
                        "relevance_score": 1 - results['distances'][0][i] if results['distances'] else 0.8
                    })
            
            logger.info(f"Found {len(formatted_results)} relevant documents")
            return {
                "query": query,
                "results": formatted_results,
                "total_found": len(formatted_results)
            }
            
        except Exception as e:
            logger.error(f"Failed to search documents: {e}")
            return {
                "query": query,
                "results": [],
                "total_found": 0,
                "error": str(e)
            }
    
    def generate_response(self, query: str, context: str = "") -> Dict[str, Any]:
        """Generate a response based on query and context"""
        logger.info(f"Generating response for: {query}")
        
        try:
            # Search for relevant documents
            search_results = self.search_documents(query, limit=3)
            
            # Build context from search results
            if search_results['results']:
                context_docs = []
                for result in search_results['results']:
                    context_docs.append(f"Title: {result['title']}\nContent: {result['content']}")
                context = "\n\n".join(context_docs)
            
            # Simple response generation (you can replace this with an LLM)
            if context:
                response = f"Based on the available information:\n\n{context}\n\nThis should help answer your question: {query}"
            else:
                response = f"I don't have specific information about '{query}' in my knowledge base. Please add relevant documents first."
            
            return {
                "response": response,
                "query": query,
                "context_used": bool(context),
                "sources": [r['title'] for r in search_results['results']]
            }
            
        except Exception as e:
            logger.error(f"Failed to generate response: {e}")
            return {
                "response": f"Sorry, I encountered an error while processing your query: {query}",
                "query": query,
                "context_used": False,
                "error": str(e)
            }
    
    def get_document_count(self) -> int:
        """Get total number of documents"""
        try:
            if self.collection:
                return self.collection.count()
            return 0
        except Exception as e:
            logger.error(f"Failed to get document count: {e}")
            return 0
    
    def clear_documents(self) -> Dict[str, Any]:
        """Clear all documents"""
        try:
            if self.collection:
                # Get all document IDs
                all_docs = self.collection.get()
                if all_docs['ids']:
                    self.collection.delete(ids=all_docs['ids'])
                    count = len(all_docs['ids'])
                    logger.info(f"Cleared {count} documents")
                    return {"status": "success", "message": f"Cleared {count} documents"}
                else:
                    return {"status": "success", "message": "No documents to clear"}
            return {"status": "error", "message": "Collection not available"}
        except Exception as e:
            logger.error(f"Failed to clear documents: {e}")
            return {"status": "error", "message": str(e)}

# Initialize RAG service instance
rag_service = RAGService()