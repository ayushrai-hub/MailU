"""
Batch embedding generation pipeline.

This module provides functionality to process emails in batches,
generate embeddings, and store them in ChromaDB.
"""

import logging
from typing import List, Dict, Tuple, Optional, Any
from sqlalchemy.orm import Session
from tqdm import tqdm
import numpy as np

from src.models.email_models import Email
from src.embeddings.embedding_service import EmbeddingService
from src.embeddings.email_chunker import EmailChunker
from src.vector_db.chroma_service import ChromaService

logger = logging.getLogger(__name__)


class EmbeddingPipeline:
    """Pipeline for batch processing emails to embeddings and ChromaDB."""
    
    def __init__(
        self,
        embedding_service: EmbeddingService,
        chroma_service: ChromaService,
        db_session: Session
    ):
        """
        Initialize the embedding pipeline.
        
        Args:
            embedding_service: EmbeddingService instance for generating embeddings
            chroma_service: ChromaService instance for storing embeddings
            db_session: SQLAlchemy database session
        """
        self.embedding_service = embedding_service
        self.chroma_service = chroma_service
        self.db_session = db_session
        self.chunker = EmailChunker()
    
    def generate_all_embeddings(
        self,
        batch_size: int = 100,
        chunk_size: int = 512,
        start_from: Optional[int] = None,
        limit: Optional[int] = None,
        show_progress: bool = True
    ) -> Dict[str, Any]:
        """
        Generate embeddings for all emails in the database.
        
        Args:
            batch_size: Number of emails to process per batch (default: 100)
            chunk_size: Maximum tokens per chunk (default: 512)
            start_from: Optional email ID to start from (for resuming)
            limit: Optional limit on number of emails to process
            show_progress: Whether to show progress bar (default: True)
            
        Returns:
            Dictionary with statistics:
            - total_emails: Total emails processed
            - success_count: Number of emails successfully processed
            - failure_count: Number of emails that failed
            - total_chunks: Total chunks created
            - total_embeddings: Total embeddings generated
        """
        logger.info("Starting embedding generation pipeline")
        
        # Fetch emails from database
        query = self.db_session.query(Email)
        
        if start_from:
            query = query.filter(Email.id >= start_from)
        
        if limit:
            query = query.limit(limit)
        
        emails = query.all()
        total_emails = len(emails)
        
        if total_emails == 0:
            logger.warning("No emails found in database")
            return {
                "total_emails": 0,
                "success_count": 0,
                "failure_count": 0,
                "total_chunks": 0,
                "total_embeddings": 0
            }
        
        logger.info(f"Processing {total_emails} emails in batches of {batch_size}")
        
        # Process in batches
        stats = {
            "total_emails": total_emails,
            "success_count": 0,
            "failure_count": 0,
            "total_chunks": 0,
            "total_embeddings": 0
        }
        
        # Process emails in batches
        iterator = tqdm(
            range(0, total_emails, batch_size),
            desc="Processing email batches",
            disable=not show_progress
        )
        
        for i in iterator:
            batch_emails = emails[i:i + batch_size]
            success, failure, chunks, embeddings = self.process_email_batch(
                batch_emails,
                chunk_size=chunk_size,
                show_progress=False
            )
            
            stats["success_count"] += success
            stats["failure_count"] += failure
            stats["total_chunks"] += chunks
            stats["total_embeddings"] += embeddings
            
            # Update progress bar
            if show_progress:
                iterator.set_postfix({
                    "success": stats["success_count"],
                    "failed": stats["failure_count"],
                    "chunks": stats["total_chunks"]
                })
        
        logger.info(
            f"✅ Pipeline complete: {stats['success_count']} succeeded, "
            f"{stats['failure_count']} failed, {stats['total_chunks']} chunks"
        )
        
        return stats
    
    def process_email_batch(
        self,
        emails: List[Email],
        chunk_size: int = 512,
        show_progress: bool = False
    ) -> Tuple[int, int, int, int]:
        """
        Process a batch of emails: chunk, embed, and store.
        
        Args:
            emails: List of Email objects to process
            chunk_size: Maximum tokens per chunk (default: 512)
            show_progress: Whether to show progress (default: False)
            
        Returns:
            Tuple of (success_count, failure_count, total_chunks, total_embeddings)
        """
        success_count = 0
        failure_count = 0
        total_chunks = 0
        total_embeddings = 0
        
        iterator = emails if not show_progress else tqdm(emails, desc="Processing emails")
        
        for email in iterator:
            try:
                chunks, embeddings = self._process_single_email(email, chunk_size)
                
                # Store embeddings in ChromaDB
                self._store_embeddings(email, chunks, embeddings)
                
                success_count += 1
                total_chunks += len(chunks)
                total_embeddings += len(embeddings)
                
            except Exception as e:
                logger.error(f"Failed to process email {email.id} ({email.gmail_id}): {e}")
                failure_count += 1
                continue
        
        return success_count, failure_count, total_chunks, total_embeddings
    
    def _process_single_email(
        self,
        email: Email,
        chunk_size: int = 512
    ) -> Tuple[List[Dict[str, Any]], np.ndarray]:
        """
        Process a single email: extract text, chunk, and generate embeddings.
        
        Args:
            email: Email object to process
            chunk_size: Maximum tokens per chunk
            
        Returns:
            Tuple of (chunks_list, embeddings_array)
        """
        # Extract email text
        email_text = self._extract_email_text(email)
        
        if not email_text or not email_text.strip():
            logger.warning(f"Email {email.id} has no text content, skipping")
            raise ValueError("Email has no text content")
        
        # Chunk email if necessary
        chunks = self.chunker.chunk_email(email_text, max_tokens=chunk_size)
        
        if not chunks:
            logger.warning(f"No chunks generated for email {email.id}")
            raise ValueError("No chunks generated")
        
        # Extract chunk texts
        chunk_texts = [chunk["chunk_text"] for chunk in chunks]
        
        # Generate embeddings for all chunks
        embeddings = self.embedding_service.generate_embeddings_batch(
            chunk_texts,
            batch_size=32,
            show_progress=False
        )
        
        return chunks, embeddings
    
    def _extract_email_text(self, email: Email) -> str:
        """
        Extract text content from email for embedding.
        
        Args:
            email: Email object
            
        Returns:
            Combined text: "subject + body_text"
        """
        parts = []
        
        # Add subject
        if email.subject:
            parts.append(email.subject)
        
        # Add body text
        if email.body_text:
            parts.append(email.body_text)
        elif email.body_html:
            # Fallback to HTML if no plain text (just use HTML as-is for now)
            # In production, you might want to extract text from HTML
            parts.append(email.body_html)
        
        return " ".join(parts).strip()
    
    def _store_embeddings(
        self,
        email: Email,
        chunks: List[Dict[str, Any]],
        embeddings: np.ndarray
    ) -> None:
        """
        Store embeddings in ChromaDB with metadata.
        
        Args:
            email: Email object
            chunks: List of chunk dictionaries
            embeddings: Numpy array of embeddings (shape: [num_chunks, embedding_dim])
        """
        if len(chunks) != len(embeddings):
            raise ValueError(f"Chunks ({len(chunks)}) and embeddings ({len(embeddings)}) count mismatch")
        
        # Prepare data for ChromaDB
        ids = []
        embedding_list = []
        metadatas = []
        documents = []
        
        for i, chunk in enumerate(chunks):
            # Generate unique ID for this chunk
            chunk_id = f"{email.id}_chunk_{chunk['chunk_index']}"
            ids.append(chunk_id)
            
            # Convert embedding to list
            embedding_list.append(embeddings[i].tolist())
            
            # Prepare metadata
            metadata = {
                "email_id": str(email.id),
                "gmail_id": email.gmail_id or "",
                "chunk_index": chunk["chunk_index"],
                "total_chunks": chunk["total_chunks"],
                "category": email.category or "uncategorized",
                "date": email.date.isoformat() if email.date else "",
                "from_email": email.from_email or "",
                "subject": (email.subject or "")[:200]  # Truncate long subjects
            }
            metadatas.append(metadata)
            
            # Store chunk text as document
            documents.append(chunk["chunk_text"])
        
        # Store in ChromaDB
        self.chroma_service.add_embeddings(
            ids=ids,
            embeddings=embedding_list,
            metadatas=metadatas,
            documents=documents
        )
        
        logger.debug(f"Stored {len(chunks)} embeddings for email {email.id}")
    
    def __repr__(self):
        return f"<EmbeddingPipeline(embedding_service={self.embedding_service}, chroma_service={self.chroma_service})>"
