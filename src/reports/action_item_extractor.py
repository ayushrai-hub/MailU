"""
Action Item Extractor - Extract action items from emails using LLM.

This module provides functionality to extract actionable items from email content
using Ollama LLM service.
"""

import logging
import re
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from datetime import datetime

from src.models.email_models import Email
from src.llm.ollama_service import OllamaService

logger = logging.getLogger(__name__)


@dataclass
class ActionItem:
    """Represents an extracted action item."""
    title: str
    description: str
    priority: str  # "high", "medium", "low"
    due_date: Optional[str] = None
    source_email: Optional[Email] = None


class ActionItemExtractor:
    """Extract action items from emails using LLM."""
    
    # Prompt template for extracting action items
    EXTRACTION_PROMPT = """Analyze the following emails and extract all action items. 
For each action item, provide:
1. A clear, concise title
2. A description of what needs to be done
3. Priority level (high, medium, or low) - based on urgency and importance
4. Due date if mentioned (format: YYYY-MM-DD or "Not specified")

Format your response as a JSON list with the following structure:
[
  {{
    "title": "Action item title",
    "description": "Detailed description",
    "priority": "high|medium|low",
    "due_date": "YYYY-MM-DD or null"
  }}
]

Emails to analyze:
{email_text}

Respond with ONLY the JSON array, no additional text."""

    def __init__(self, ollama_service: Optional[OllamaService] = None):
        """
        Initialize action item extractor.
        
        Args:
            ollama_service: Optional OllamaService instance (creates new if not provided)
        """
        self.ollama_service = ollama_service
        if self.ollama_service is None:
            try:
                self.ollama_service = OllamaService()
            except Exception as e:
                logger.warning(f"Could not initialize OllamaService: {e}")
                self.ollama_service = None
    
    def extract_action_items(
        self,
        emails: List[Email],
        max_emails: int = 50
    ) -> List[ActionItem]:
        """
        Extract action items from a list of emails.
        
        Args:
            emails: List of Email objects to analyze
            max_emails: Maximum number of emails to process (to avoid token limits)
            
        Returns:
            List of ActionItem objects
            
        Raises:
            RuntimeError: If LLM service is not available or extraction fails
        """
        if not emails:
            logger.info("No emails provided for action item extraction")
            return []
        
        if self.ollama_service is None:
            logger.warning("OllamaService not available, cannot extract action items")
            raise RuntimeError("OllamaService not available for action item extraction")
        
        try:
            # Limit number of emails to avoid token limits
            emails_to_process = emails[:max_emails]
            logger.info(f"Extracting action items from {len(emails_to_process)} emails")
            
            # Prepare email text for LLM
            email_text = self._prepare_email_text(emails_to_process)
            
            # Create extraction prompt
            prompt = self.EXTRACTION_PROMPT.format(email_text=email_text)
            
            # Call LLM
            response = self.ollama_service.generate(
                prompt=prompt,
                temperature=0.3,  # Lower temperature for more consistent extraction
                max_tokens=2000
            )
            
            # Parse response
            action_items = self._parse_llm_response(response, emails_to_process)
            
            logger.info(f"Extracted {len(action_items)} action items")
            return action_items
            
        except Exception as e:
            logger.error(f"Failed to extract action items: {e}", exc_info=True)
            raise RuntimeError(f"Action item extraction failed: {e}") from e
    
    def _prepare_email_text(self, emails: List[Email]) -> str:
        """
        Prepare email text for LLM processing.
        
        Args:
            emails: List of Email objects
            
        Returns:
            Formatted string with email content
        """
        email_parts = []
        
        for email in emails:
            email_str = f"Subject: {email.subject or 'No Subject'}\n"
            email_str += f"From: {email.from_email}\n"
            email_str += f"Date: {email.date.isoformat() if email.date else 'Unknown'}\n"
            
            # Use summary if available, otherwise use body text (truncated)
            if email.summary:
                email_str += f"Summary: {email.summary}\n"
            elif email.body_text:
                # Truncate body text to 500 chars to avoid token limits
                body_preview = email.body_text[:500]
                if len(email.body_text) > 500:
                    body_preview += "..."
                email_str += f"Content: {body_preview}\n"
            
            email_str += "---\n"
            email_parts.append(email_str)
        
        return "\n".join(email_parts)
    
    def _parse_llm_response(
        self,
        response: str,
        source_emails: List[Email]
    ) -> List[ActionItem]:
        """
        Parse LLM response and convert to ActionItem objects.
        
        Args:
            response: LLM response string (should be JSON)
            source_emails: List of source emails for reference
            
        Returns:
            List of ActionItem objects
        """
        import json
        import re
        
        action_items = []
        
        try:
            # Try to extract JSON array from response
            # Remove markdown code blocks if present
            response_clean = response.strip()
            if response_clean.startswith("```"):
                # Remove code block markers
                response_clean = re.sub(r'```(?:json)?\s*', '', response_clean, flags=re.MULTILINE)
                response_clean = response_clean.rstrip('`')
            
            # Parse JSON
            items_data = json.loads(response_clean)
            
            if not isinstance(items_data, list):
                logger.warning(f"LLM response is not a list: {type(items_data)}")
                return []
            
            # Create ActionItem objects
            for item_data in items_data:
                if not isinstance(item_data, dict):
                    continue
                
                action_item = ActionItem(
                    title=item_data.get("title", "Untitled Action"),
                    description=item_data.get("description", ""),
                    priority=item_data.get("priority", "medium").lower(),
                    due_date=item_data.get("due_date") if item_data.get("due_date") else None,
                    source_email=source_emails[0] if source_emails else None  # Default to first email
                )
                
                # Validate priority
                if action_item.priority not in ["high", "medium", "low"]:
                    action_item.priority = "medium"
                
                action_items.append(action_item)
            
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"Response content: {response[:500]}")
            # Fallback: Try to extract simple action items from text
            action_items = self._fallback_extraction(response, source_emails)
        except Exception as e:
            logger.error(f"Error parsing action items: {e}", exc_info=True)
        
        return action_items
    
    def _fallback_extraction(
        self,
        response: str,
        source_emails: List[Email]
    ) -> List[ActionItem]:
        """
        Fallback extraction method when JSON parsing fails.
        
        Args:
            response: LLM response text
            source_emails: Source emails
            
        Returns:
            List of ActionItem objects (may be empty)
        """
        # Simple fallback: look for numbered lists or bullet points
        action_items = []
        
        lines = response.split("\n")
        current_item = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect list items (numbered or bulleted)
            if re.match(r'^\d+\.', line) or line.startswith('-') or line.startswith('*'):
                if current_item:
                    action_items.append(current_item)
                
                # Extract title
                title = re.sub(r'^\d+\.\s*', '', line)
                title = re.sub(r'^[-*]\s*', '', title)
                
                current_item = ActionItem(
                    title=title[:100],  # Limit title length
                    description="",
                    priority="medium",
                    source_email=source_emails[0] if source_emails else None
                )
            elif current_item:
                # Add to description
                current_item.description += line + " "
        
        if current_item:
            action_items.append(current_item)
        
        return action_items
