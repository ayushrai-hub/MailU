"""
Privacy Service
Provides data deletion and privacy management features for GDPR/compliance.
"""

import logging
import shutil
from pathlib import Path
from typing import Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import delete

from src.models.email_models import Email, Attachment, Thread, Category, SearchHistory, SavedSearch
from src.db.database import get_engine, get_session_local, drop_database
from src.vector_db.chroma_service import ChromaService

logger = logging.getLogger(__name__)


class PrivacyService:
    """Service for managing user privacy and data deletion."""
    
    def __init__(
        self,
        database_url: str = "sqlite:///./mailu.db",
        chroma_persist_dir: str = "data/chroma_data",
        attachments_dir: str = "data/attachments"
    ):
        """
        Initialize privacy service.
        
        Args:
            database_url: Database connection URL
            chroma_persist_dir: ChromaDB persistence directory
            attachments_dir: Directory containing attachment files
        """
        self.database_url = database_url
        self.engine = get_engine(database_url)
        self.SessionLocal = get_session_local(self.engine)
        self.chroma_persist_dir = Path(chroma_persist_dir)
        self.attachments_dir = Path(attachments_dir)
        logger.info("PrivacyService initialized")
    
    def delete_all_data(self, include_attachments: bool = True, include_vectors: bool = True) -> Dict[str, int]:
        """
        Delete all user data from the system.
        
        ⚠️ WARNING: This operation is irreversible!
        
        Args:
            include_attachments: If True, delete attachment files from disk
            include_vectors: If True, delete embeddings from ChromaDB
            
        Returns:
            Dictionary with deletion counts for each data type
        """
        deletion_counts = {
            "emails": 0,
            "attachments": 0,
            "threads": 0,
            "categories": 0,
            "search_history": 0,
            "saved_searches": 0,
            "vectors": 0,
            "attachment_files": 0
        }
        
        session = self.SessionLocal()
        
        try:
            logger.warning("⚠️ Starting complete data deletion...")
            
            # Delete emails (cascades to attachments via foreign key)
            emails_deleted = session.query(Email).count()
            session.execute(delete(Email))
            deletion_counts["emails"] = emails_deleted
            logger.info(f"Deleted {emails_deleted} emails")
            
            # Delete threads
            threads_deleted = session.query(Thread).count()
            session.execute(delete(Thread))
            deletion_counts["threads"] = threads_deleted
            logger.info(f"Deleted {threads_deleted} threads")
            
            # Delete attachments (if any remain)
            attachments_deleted = session.query(Attachment).count()
            session.execute(delete(Attachment))
            deletion_counts["attachments"] = attachments_deleted
            logger.info(f"Deleted {attachments_deleted} attachments")
            
            # Delete search history
            search_history_deleted = session.query(SearchHistory).count()
            session.execute(delete(SearchHistory))
            deletion_counts["search_history"] = search_history_deleted
            logger.info(f"Deleted {search_history_deleted} search history entries")
            
            # Delete saved searches
            saved_searches_deleted = session.query(SavedSearch).count()
            session.execute(delete(SavedSearch))
            deletion_counts["saved_searches"] = saved_searches_deleted
            logger.info(f"Deleted {saved_searches_deleted} saved searches")
            
            # Note: Keep categories as they're system defaults, but reset counts
            categories = session.query(Category).all()
            for category in categories:
                category.email_count = 0
            deletion_counts["categories"] = len(categories)
            logger.info(f"Reset {len(categories)} categories")
            
            session.commit()
            logger.info("✅ Database records deleted successfully")
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error deleting database records: {e}")
            raise
        finally:
            session.close()
        
        # Delete attachment files from disk
        if include_attachments and self.attachments_dir.exists():
            try:
                # Count files before deletion
                file_count = sum(1 for _ in self.attachments_dir.rglob("*") if _.is_file())
                
                # Delete all files in attachments directory
                for file_path in self.attachments_dir.rglob("*"):
                    if file_path.is_file():
                        file_path.unlink()
                        deletion_counts["attachment_files"] += 1
                
                # Try to remove empty directories (keep structure)
                try:
                    for dir_path in sorted(self.attachments_dir.rglob("*"), reverse=True):
                        if dir_path.is_dir() and not any(dir_path.iterdir()):
                            dir_path.rmdir()
                except Exception:
                    pass  # Ignore directory removal errors
                
                logger.info(f"Deleted {deletion_counts['attachment_files']} attachment files")
            except Exception as e:
                logger.error(f"Error deleting attachment files: {e}")
        
        # Delete vectors from ChromaDB
        if include_vectors:
            try:
                chroma_service = ChromaService(persist_directory=str(self.chroma_persist_dir))
                vector_count = chroma_service.get_collection_count()
                chroma_service.reset_collection()
                deletion_counts["vectors"] = vector_count
                logger.info(f"Deleted {vector_count} embeddings from ChromaDB")
            except Exception as e:
                logger.error(f"Error deleting vectors: {e}")
        
        logger.warning("✅ Complete data deletion finished")
        return deletion_counts
    
    def delete_user_data_by_email(self, email_address: str) -> Dict[str, int]:
        """
        Delete all data associated with a specific email address.
        
        Args:
            email_address: Email address to delete data for
            
        Returns:
            Dictionary with deletion counts
        """
        deletion_counts = {
            "emails": 0,
            "attachments": 0
        }
        
        session = self.SessionLocal()
        
        try:
            # Find emails from/to this address
            from_emails = session.query(Email).filter(Email.from_email == email_address).all()
            to_emails = session.query(Email).filter(
                Email.to_emails.contains([{"email": email_address}])
            ).all()
            
            all_emails = list(set(from_emails + to_emails))
            deletion_counts["emails"] = len(all_emails)
            
            # Delete emails (cascades to attachments)
            for email in all_emails:
                session.delete(email)
            
            session.commit()
            logger.info(f"Deleted {len(all_emails)} emails for {email_address}")
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error deleting user data: {e}")
            raise
        finally:
            session.close()
        
        return deletion_counts
    
    def export_user_data(self, output_file: str = "user_data_export.json") -> Dict:
        """
        Export all user data for GDPR compliance (right to data portability).
        
        Args:
            output_file: Path to output JSON file
            
        Returns:
            Dictionary containing all user data
        """
        import json
        from datetime import datetime
        
        session = self.SessionLocal()
        export_data = {
            "export_date": datetime.now().isoformat(),
            "emails": [],
            "threads": [],
            "categories": [],
            "search_history": [],
            "saved_searches": []
        }
        
        try:
            # Export emails
            emails = session.query(Email).all()
            for email in emails:
                export_data["emails"].append(email.to_dict())
            
            # Export threads
            threads = session.query(Thread).all()
            for thread in threads:
                export_data["threads"].append(thread.to_dict())
            
            # Export categories
            categories = session.query(Category).all()
            for category in categories:
                export_data["categories"].append({
                    "name": category.name,
                    "email_count": category.email_count
                })
            
            # Export search history
            searches = session.query(SearchHistory).all()
            for search in searches:
                export_data["search_history"].append({
                    "query": search.query,
                    "results_count": search.results_count,
                    "timestamp": search.timestamp.isoformat() if search.timestamp else None
                })
            
            # Export saved searches
            saved_searches = session.query(SavedSearch).all()
            for saved_search in saved_searches:
                export_data["saved_searches"].append(saved_search.to_dict())
            
            # Write to file
            output_path = Path(output_file)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False, default=str)
            
            logger.info(f"✅ Data export completed: {output_path}")
            logger.info(f"Exported {len(export_data['emails'])} emails, {len(export_data['threads'])} threads")
            
            return export_data
            
        except Exception as e:
            logger.error(f"Error exporting user data: {e}")
            raise
        finally:
            session.close()
