#!/usr/bin/env python3
"""
Script to encrypt existing plain text token.json file
Run this script to migrate from plain text token.json to encrypted token.json.enc
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auth.token_encryption import encrypt_token
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Encrypt existing token.json file"""
    token_path = Path("token.json")
    encrypted_path = token_path.with_suffix('.enc')
    
    # Check if plain token exists
    if not token_path.exists():
        logger.info(f"Plain token file not found: {token_path}")
        if encrypted_path.exists():
            logger.info(f"Encrypted token already exists: {encrypted_path}")
            logger.info("Token is already encrypted. No action needed.")
        else:
            logger.warning("No token file found. Please authenticate first.")
        return
    
    # Check if already encrypted
    if encrypted_path.exists():
        logger.info(f"Encrypted token already exists: {encrypted_path}")
        logger.info("Removing plain token file for security...")
        token_path.unlink()
        logger.info("Plain token file removed.")
        return
    
    # Read and encrypt
    logger.info(f"Reading plain token file: {token_path}")
    try:
        token_json = token_path.read_text()
        logger.info("Encrypting token...")
        
        if encrypt_token(token_json, str(token_path)):
            logger.info("✅ Token encrypted successfully!")
            logger.info(f"Encrypted file: {encrypted_path}")
            logger.info(f"Plain file removed: {token_path}")
            logger.info("Token is now secure with 600 permissions.")
        else:
            logger.error("❌ Failed to encrypt token")
            sys.exit(1)
    except Exception as e:
        logger.error(f"Error encrypting token: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
