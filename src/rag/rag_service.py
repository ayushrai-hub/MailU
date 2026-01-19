"""
RAG (Retrieval-Augmented Generation) service.

This module provides functionality to answer questions about emails
using semantic search and LLM generation.
"""

import logging
from typing import List, Dict, Optional, Any
from sqlalchemy.orm import Session

from src.search.semantic_search import SemanticSearch
from src.llm.ollama_service import OllamaService
from src.rag.prompt_templates import PromptTemplates
from src.utils.input_sanitizer import sanitize_query

logger = logging.getLogger(__name__)


class RAGService:
    """Service for RAG-based email queries."""
    
    def __init__(
        self, 
        semantic_search: SemanticSearch, 
        ollama_service: OllamaService
    ):
        """
        Initialize the RAG service.
        
        Args:
            semantic_search: SemanticSearch instance for retrieving relevant emails
            ollama_service: OllamaService instance for LLM generation
        """
        self.semantic_search = semantic_search
        self.ollama_service = ollama_service
        self.prompt_templates = PromptTemplates()
        
        logger.info("RAG service initialized")
    
    def query(
        self, 
        user_query: str, 
        k: int = 5, 
        filters: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Dict[str, Any]:
        """
        Main RAG query method.
        
        Args:
            user_query: User's question
            k: Number of emails to retrieve (default: 5)
            filters: Optional metadata filters (e.g., {"category": "academic"})
            conversation_history: Optional conversation history for context
            temperature: LLM temperature (default: 0.7)
            max_tokens: Maximum tokens to generate (default: 1000)
            
        Returns:
            Dictionary with:
            - answer: Generated answer text
            - sources: List of source emails
            - context_emails: List of retrieved emails with metadata
            - query: Original user query
        """
        # Sanitize input
        try:
            user_query = sanitize_query(user_query)
        except ValueError as e:
            logger.warning(f"Invalid query provided: {e}")
            return {
                "answer": "Please provide a valid question.",
                "sources": [],
                "context_emails": [],
                "query": user_query
            }
        
        try:
            # Retrieve relevant emails
            logger.debug(f"RAG query: '{user_query[:50]}...', k={k}")
            context_emails = self.retrieve_context(user_query, k=k, filters=filters)
            
            if not context_emails:
                logger.warning(f"No relevant emails found for query: {user_query}")
                return {
                    "answer": "I don't have any relevant emails that match your query. Please try rephrasing your question or check if you have emails related to this topic.",
                    "sources": [],
                    "context_emails": [],
                    "query": user_query
                }
            
            # Generate answer using RAG
            answer = self.query_with_context(
                user_query=user_query,
                context_emails=context_emails,
                conversation_history=conversation_history,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Extract source emails with Gmail links
            sources = []
            for result in context_emails:
                email = result.get('email')
                if email:
                    if isinstance(email, dict):
                        gmail_id = email.get('gmail_id', '')
                        gmail_link = email.get('gmail_link', '')
                        if not gmail_link and gmail_id:
                            # Generate Gmail link if not present
                            gmail_link = f"https://mail.google.com/mail/u/0/#inbox/{gmail_id}"
                        
                        sources.append({
                            "subject": email.get('subject', 'No Subject'),
                            "from_email": email.get('from_email', 'Unknown'),
                            "from_name": email.get('from_name', ''),
                            "date": email.get('date', ''),
                            "gmail_link": gmail_link,
                            "gmail_id": gmail_id,
                            "similarity_score": result.get('similarity_score', 0.0)
                        })
                    else:
                        # Email object
                        gmail_id = getattr(email, 'gmail_id', '') or ''
                        gmail_link = getattr(email, 'gmail_link', '') or ''
                        if not gmail_link and gmail_id:
                            # Generate Gmail link if not present
                            gmail_link = f"https://mail.google.com/mail/u/0/#inbox/{gmail_id}"
                        
                        sources.append({
                            "subject": getattr(email, 'subject', 'No Subject') or 'No Subject',
                            "from_email": getattr(email, 'from_email', 'Unknown') or 'Unknown',
                            "from_name": getattr(email, 'from_name', '') or '',
                            "date": getattr(email, 'date', ''),
                            "gmail_link": gmail_link,
                            "gmail_id": gmail_id,
                            "similarity_score": result.get('similarity_score', 0.0),
                            "email": email  # Keep reference for potential future use
                        })
            
            logger.debug(f"RAG query completed: answer length={len(answer)}")
            
            return {
                "answer": answer,
                "sources": sources,
                "context_emails": context_emails,
                "query": user_query
            }
            
        except Exception as e:
            logger.error(f"RAG query failed: {e}")
            return {
                "answer": f"I encountered an error while processing your query: {str(e)}. Please try again.",
                "sources": [],
                "context_emails": [],
                "query": user_query
            }
    
    def query_with_context(
        self, 
        user_query: str, 
        context_emails: List[Dict[str, Any]], 
        conversation_history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """
        Query LLM with provided context emails.
        
        Args:
            user_query: User's question
            context_emails: List of email dictionaries from semantic search
            conversation_history: Optional conversation history
            temperature: LLM temperature (default: 0.7)
            max_tokens: Maximum tokens to generate (default: 1000)
            
        Returns:
            Generated answer text
        """
        if not context_emails:
            return "I don't have any relevant emails to answer your question."
        
        try:
            # Build prompt based on query type
            # Simple heuristic: check if query contains summary keywords
            query_lower = user_query.lower()
            if any(keyword in query_lower for keyword in ['summarize', 'summary', 'overview', 'recap']):
                prompt = self.prompt_templates.build_summary_prompt(
                    user_query=user_query,
                    context_emails=context_emails
                )
            else:
                prompt = self.prompt_templates.build_general_prompt(
                    user_query=user_query,
                    context_emails=context_emails,
                    conversation_history=conversation_history
                )
            
            # Prepare messages for Ollama
            messages = [
                {"role": "system", "content": self.prompt_templates.SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
            
            # Add conversation history if provided
            if conversation_history:
                # Insert history before the user prompt
                for exchange in conversation_history[-5:]:  # Last 5 exchanges
                    role = exchange.get('role', 'user')
                    content = exchange.get('content', '')
                    if role in ['user', 'assistant'] and content:
                        messages.insert(-1, {"role": role, "content": content})
            
            # Generate answer
            logger.debug(f"Generating answer with {len(context_emails)} context emails")
            answer = self.ollama_service.chat(
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return answer.strip()
            
        except Exception as e:
            logger.error(f"Failed to generate answer: {e}")
            raise RuntimeError(f"Failed to generate answer: {e}")
    
    def retrieve_context(
        self, 
        query: str, 
        k: int = 5, 
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant emails for a query.
        
        Args:
            query: Search query text
            k: Number of emails to retrieve (default: 5)
            filters: Optional metadata filters
            
        Returns:
            List of email dictionaries with metadata
        """
        try:
            results = self.semantic_search.search(
                query=query,
                k=k,
                filters=filters
            )
            return results
        except Exception as e:
            logger.error(f"Failed to retrieve context: {e}")
            return []
    
    def search_by_category(
        self, 
        query: str, 
        category: str, 
        k: int = 5,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Search and answer query within a specific category.
        
        Args:
            query: User's question
            category: Email category to filter by
            k: Number of emails to retrieve (default: 5)
            conversation_history: Optional conversation history
            
        Returns:
            RAG response dictionary
        """
        filters = {"category": category}
        return self.query(
            user_query=query,
            k=k,
            filters=filters,
            conversation_history=conversation_history
        )
    
    def search_by_date_range(
        self, 
        query: str, 
        start_date: Any, 
        end_date: Any, 
        k: int = 5,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Search and answer query within a date range.
        
        Args:
            query: User's question
            start_date: Start date (datetime or ISO string)
            end_date: End date (datetime or ISO string)
            k: Number of emails to retrieve (default: 5)
            conversation_history: Optional conversation history
            
        Returns:
            RAG response dictionary
        """
        from datetime import datetime
        
        # Convert to datetime if needed
        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        
        # Use semantic search's date range method
        context_emails = self.semantic_search.search_by_date_range(
            query=query,
            start_date=start_date,
            end_date=end_date,
            k=k
        )
        
        if not context_emails:
            return {
                "answer": f"I don't have any relevant emails in the specified date range.",
                "sources": [],
                "context_emails": [],
                "query": query
            }
        
        # Generate answer
        answer = self.query_with_context(
            user_query=query,
            context_emails=context_emails,
            conversation_history=conversation_history
        )
        
        # Extract sources
        sources = []
        for result in context_emails:
            email = result.get('email')
            if email:
                if isinstance(email, dict):
                    sources.append({
                        "subject": email.get('subject', 'No Subject'),
                        "from_email": email.get('from_email', 'Unknown'),
                        "date": email.get('date', ''),
                        "similarity_score": result.get('similarity_score', 0.0)
                    })
                else:
                    sources.append({
                        "subject": getattr(email, 'subject', 'No Subject') or 'No Subject',
                        "from_email": getattr(email, 'from_email', 'Unknown') or 'Unknown',
                        "date": getattr(email, 'date', ''),
                        "similarity_score": result.get('similarity_score', 0.0)
                    })
        
        return {
            "answer": answer,
            "sources": sources,
            "context_emails": context_emails,
            "query": query
        }
    
    def __repr__(self) -> str:
        return f"<RAGService(semantic_search={self.semantic_search}, ollama_service={self.ollama_service})>"
