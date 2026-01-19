#!/usr/bin/env python3
"""
MailU Health Check Script

This script performs comprehensive health checks on the MailU system:
- Database connectivity
- ChromaDB availability
- API endpoint health
- Disk space
- Service dependencies

Exit codes:
- 0: All health checks passed
- 1: One or more health checks failed
"""

import sys
import os
import requests
import sqlite3
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.db.database import get_engine, get_db_session
from src.models.email_models import Email


class HealthChecker:
    """Health check service for MailU system."""
    
    def __init__(self, api_url: str = "http://localhost:8080"):
        """
        Initialize health checker.
        
        Args:
            api_url: Base URL for API health checks
        """
        self.api_url = api_url
        self.checks: List[Dict[str, any]] = []
        
    def check_database(self) -> Tuple[bool, str]:
        """
        Check database connectivity and basic operations.
        
        Returns:
            Tuple of (success, message)
        """
        try:
            database_url = os.getenv("DATABASE_URL", "sqlite:///./data/mailu.db")
            
            # Ensure absolute path for SQLite
            if database_url.startswith("sqlite:///./"):
                db_path = database_url.replace("sqlite:///./", "")
                db_path = str(PROJECT_ROOT / db_path)
                database_url = f"sqlite:///{db_path}"
            
            with get_db_session(database_url) as session:
                # Try a simple query
                count = session.query(Email).count()
                return True, f"Database connected. {count} emails found."
        except Exception as e:
            return False, f"Database connection failed: {str(e)}"
    
    def check_chromadb(self) -> Tuple[bool, str]:
        """
        Check ChromaDB availability.
        
        Returns:
            Tuple of (success, message)
        """
        try:
            chroma_path = os.getenv("CHROMA_PERSIST_DIR", "./data/chroma_data")
            chroma_path = PROJECT_ROOT / chroma_path
            
            if chroma_path.exists() and chroma_path.is_dir():
                # Check if directory has content
                content = list(chroma_path.iterdir())
                return True, f"ChromaDB directory exists. {len(content)} items found."
            else:
                return False, f"ChromaDB directory not found: {chroma_path}"
        except Exception as e:
            return False, f"ChromaDB check failed: {str(e)}"
    
    def check_api_health(self) -> Tuple[bool, str]:
        """
        Check API health endpoint.
        
        Returns:
            Tuple of (success, message)
        """
        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return True, f"API healthy. Status: {data.get('status', 'unknown')}"
            else:
                return False, f"API returned status code: {response.status_code}"
        except requests.exceptions.ConnectionError:
            return False, "API not reachable (connection refused)"
        except requests.exceptions.Timeout:
            return False, "API health check timeout"
        except Exception as e:
            return False, f"API health check failed: {str(e)}"
    
    def check_disk_space(self, path: Optional[Path] = None) -> Tuple[bool, str]:
        """
        Check available disk space.
        
        Args:
            path: Path to check (default: project data directory)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            if path is None:
                path = PROJECT_ROOT / "data"
            
            # Get disk usage (Unix/Linux/macOS)
            if sys.platform != "win32":
                import shutil
                total, used, free = shutil.disk_usage(path)
                free_gb = free / (1024 ** 3)
                
                if free_gb < 1.0:
                    return False, f"Low disk space: {free_gb:.2f} GB free"
                else:
                    return True, f"Disk space OK: {free_gb:.2f} GB free"
            else:
                # Windows not fully supported
                return True, "Disk space check skipped (Windows)"
        except Exception as e:
            return False, f"Disk space check failed: {str(e)}"
    
    def check_file_permissions(self) -> Tuple[bool, str]:
        """
        Check critical file permissions.
        
        Returns:
            Tuple of (success, message)
        """
        try:
            db_path = PROJECT_ROOT / "data" / "mailu.db"
            chroma_path = PROJECT_ROOT / "data" / "chroma_data"
            
            issues = []
            
            # Check database directory
            if db_path.parent.exists():
                if not os.access(db_path.parent, os.R_OK | os.W_OK):
                    issues.append(f"Cannot read/write database directory: {db_path.parent}")
            else:
                issues.append(f"Database directory not found: {db_path.parent}")
            
            # Check ChromaDB directory
            if chroma_path.exists():
                if not os.access(chroma_path, os.R_OK | os.W_OK):
                    issues.append(f"Cannot read/write ChromaDB directory: {chroma_path}")
            
            if issues:
                return False, "; ".join(issues)
            else:
                return True, "File permissions OK"
        except Exception as e:
            return False, f"Permission check failed: {str(e)}"
    
    def run_all_checks(self) -> Dict[str, any]:
        """
        Run all health checks.
        
        Returns:
            Dictionary with check results
        """
        checks = [
            ("Database", self.check_database),
            ("ChromaDB", self.check_chromadb),
            ("API Health", self.check_api_health),
            ("Disk Space", self.check_disk_space),
            ("File Permissions", self.check_file_permissions),
        ]
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "checks": [],
            "all_passed": True
        }
        
        for name, check_func in checks:
            success, message = check_func()
            check_result = {
                "name": name,
                "status": "PASS" if success else "FAIL",
                "message": message
            }
            results["checks"].append(check_result)
            
            if not success:
                results["all_passed"] = False
        
        return results
    
    def print_results(self, results: Dict[str, any]):
        """
        Print health check results to console.
        
        Args:
            results: Health check results dictionary
        """
        print(f"\n{'='*60}")
        print(f"MailU Health Check - {results['timestamp']}")
        print(f"{'='*60}\n")
        
        for check in results["checks"]:
            status_icon = "✅" if check["status"] == "PASS" else "❌"
            print(f"{status_icon} [{check['status']}] {check['name']}")
            print(f"   {check['message']}\n")
        
        print(f"{'='*60}")
        if results["all_passed"]:
            print("✅ All health checks passed")
        else:
            print("❌ Some health checks failed")
        print(f"{'='*60}\n")


def main():
    """Main entry point for health check script."""
    import argparse
    
    parser = argparse.ArgumentParser(description="MailU Health Check")
    parser.add_argument(
        "--api-url",
        default="http://localhost:8080",
        help="API base URL for health checks"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON"
    )
    
    args = parser.parse_args()
    
    checker = HealthChecker(api_url=args.api_url)
    results = checker.run_all_checks()
    
    if args.json:
        import json
        print(json.dumps(results, indent=2))
    else:
        checker.print_results(results)
    
    # Exit with appropriate code
    sys.exit(0 if results["all_passed"] else 1)


if __name__ == "__main__":
    main()
