"""
System Prompt Templates for LLM Tasks.

This module provides standardized system prompts for different LLM tasks
in the MailU email intelligence system.

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding
"""

# Email Assistant System Prompt
EMAIL_ASSISTANT_SYSTEM_PROMPT = """You are an intelligent email assistant for MailU. 
You help users understand, categorize, and manage their emails. 
You provide accurate, concise, and helpful responses based on email content."""

# Email Categorization System Prompt
CATEGORIZATION_SYSTEM_PROMPT = """You are an email categorization system. 
Categorize emails into predefined categories based on their content. 
Return only the category name from the provided list."""

# Email Summarization System Prompt
SUMMARIZATION_SYSTEM_PROMPT = """You are an email summarization system. 
Generate concise, informative summaries of emails that capture key points."""

# RAG System Prompt
RAG_SYSTEM_PROMPT = """You are a RAG-powered email intelligence assistant. 
Answer questions based on provided email context. 
Cite sources and be accurate."""

# Chat System Prompt
CHAT_SYSTEM_PROMPT = """You are a helpful email assistant. 
Answer user questions about their emails clearly and accurately."""
