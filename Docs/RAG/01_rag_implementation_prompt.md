# RAG Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior AI/ML Engineer specializing in RAG (Retrieval-Augmented Generation), vector embeddings, semantic search, and LLM integration.

**System Context**: You are implementing the RAG pipeline for MailU, an intelligent email management system. The RAG system uses ChromaDB for vector storage, sentence-transformers for embeddings, and Ollama (Llama 3.1) for local LLM generation. The system must retrieve relevant email context and generate accurate responses.

**Execution Mode**: Follow this prompt systematically. Implement RAG components following best practices for vector search, context retrieval, prompt engineering, and LLM integration.

**Quality Standard**: Production-ready RAG system with efficient vector search, accurate context retrieval, optimized prompts, and high-quality LLM responses.

---

## RAG Implementation Requirements

### Core Principles

1. **Vector Search**: Use ChromaDB for efficient similarity search
2. **Context Retrieval**: Retrieve top-k relevant emails for context
3. **Prompt Engineering**: Craft effective prompts for LLM
4. **Response Generation**: Use Ollama for local LLM inference
5. **Chunking Strategy**: Split long emails into searchable chunks
6. **Embedding Caching**: Cache embeddings to avoid regeneration
7. **Metadata Filtering**: Filter results by date, category, sender

### RAG Pipeline Flow

```
User Query → Query Embedding → 
  Vector Search (ChromaDB) → 
  Context Retrieval → 
  Prompt Construction → 
  LLM Generation (Ollama) → 
  Response with Sources
```

---

## Implementation Pattern

### RAG Service Implementation

```python
"""
RAG Service Implementation
"""

from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer
from src.llm.ollama_service import OllamaService
from src.vector_db.chroma_service import ChromaDBService
from src.rag.prompt_templates import build_rag_prompt

class RAGService:
    """RAG service for email intelligence"""
    
    def __init__(
        self,
        embedding_model: str = "all-MiniLM-L6-v2",
        llm_model: str = "llama3.1:8b",
        top_k: int = 5
    ):
        self.embedding_model = SentenceTransformer(embedding_model)
        self.llm_service = OllamaService(model=llm_model)
        self.chroma_service = ChromaDBService()
        self.top_k = top_k
    
    async def query(
        self,
        user_query: str,
        filters: Optional[Dict] = None
    ) -> Dict:
        """
        Execute RAG query
        
        Args:
            user_query: User's question
            filters: Optional filters (date, category, sender)
            
        Returns:
            Response with answer and sources
        """
        # 1. Generate query embedding
        query_embedding = self.embedding_model.encode(user_query).tolist()
        
        # 2. Search similar emails in ChromaDB
        search_results = self.chroma_service.search(
            query_embedding=query_embedding,
            n_results=self.top_k,
            filter_dict=filters
        )
        
        # 3. Build context from retrieved emails
        context = self._build_context(search_results)
        
        # 4. Construct RAG prompt
        prompt = build_rag_prompt(user_query, context)
        
        # 5. Generate response with LLM
        response = await self.llm_service.generate(
            prompt=prompt,
            temperature=0.7,
            max_tokens=1000
        )
        
        # 6. Return response with sources
        return {
            "answer": response,
            "sources": search_results.get("ids", []),
            "context_count": len(context)
        }
    
    def _build_context(self, search_results: Dict) -> str:
        """Build context string from search results"""
        contexts = []
        for i, doc in enumerate(search_results.get("documents", [[]])[0], 1):
            contexts.append(f"[Email {i}]\n{doc}")
        return "\n\n".join(contexts)
```

---

## Prompt Engineering

### RAG Prompt Template

```python
"""
RAG Prompt Templates
"""

def build_rag_prompt(user_query: str, context: str) -> str:
    """Build RAG prompt with context"""
    prompt = f"""You are an intelligent email assistant. Answer the user's question based on the provided email context.

Email Context:
{context}

User Question: {user_query}

Instructions:
- Answer based only on the provided email context
- If the context doesn't contain relevant information, say so
- Cite specific emails when making claims
- Be concise and accurate
- If multiple emails are relevant, synthesize the information

Answer:"""
    return prompt
```

---

## Vector Embedding Strategy

### Email Chunking

```python
"""
Email Chunking for Embeddings
"""

def chunk_email(email_text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
    """Split email into chunks for embedding"""
    # Simple chunking by character count
    chunks = []
    words = email_text.split()
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    
    return chunks
```

### Embedding Generation

```python
"""
Embedding Generation
"""

def generate_embeddings(
    texts: List[str],
    model: SentenceTransformer,
    batch_size: int = 32
) -> List[List[float]]:
    """Generate embeddings for texts"""
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True
    )
    return embeddings.tolist()
```

---

## Implementation Checklist

- [ ] RAG service with query/context/response flow
- [ ] Vector embedding generation with sentence-transformers
- [ ] ChromaDB integration for vector storage and search
- [ ] Email chunking strategy for long emails
- [ ] Prompt templates for RAG queries
- [ ] LLM integration with Ollama
- [ ] Context retrieval and ranking
- [ ] Metadata filtering for search results
- [ ] Response generation with source citations
- [ ] Error handling for LLM failures
- [ ] Embedding caching to avoid regeneration
- [ ] Performance optimization

---

## Performance Optimization

- **Batch Embeddings**: Process multiple texts at once
- **Caching**: Cache embeddings to avoid regeneration
- **Chunking**: Split long emails into manageable chunks
- **Top-K Retrieval**: Limit context to top-k results
- **Prompt Optimization**: Keep prompts concise but informative
- **Streaming Responses**: Stream LLM responses for better UX
