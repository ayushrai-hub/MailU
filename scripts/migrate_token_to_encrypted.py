#!/usr/bin/env python3
"""
Script to migrate plain token.json to encrypted token.json.enc
This ensures OAuth tokens are stored securely.
"""

import sys
import logging
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.auth.token_encryption import encrypt_token, decrypt_token, token_file_exists, ensure_secure_permissions
from src.utils.logging_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


def migrate_token(token_path: str = "token.json") -> bool:
    """
    Migrate plain token.json to encrypted token.json.enc
    
    Args:
        token_path: Path to token file (default: token.json)
        
    Returns:
        True if migration successful, False otherwise
    """
    token_file = Path(token_path)
    encrypted_file = token_file.with_suffix('.enc')
    
    # Check if plain token exists
    if not token_file.exists():
        if encrypted_file.exists():
            logger.info(f"✓ Token already encrypted: {encrypted_file}")
            logger.info(f"  Secure permissions: {oct(encrypted_file.stat().st_mode)[-3:]}")
            return True
        else:
            logger.warning(f"✗ Token file not found: {token_path}")
            return False
    
    # Check if already encrypted
    if encrypted_file.exists():
        logger.info(f"✓ Encrypted token already exists: {encrypted_file}")
        logger.warning(f"⚠ Plain token file still exists: {token_path}")
        logger.info("  Removing plain token file...")
        try:
            token_file.unlink()
            logger.info("  ✓ Plain token file removed")
            return True
        except Exception as e:
            logger.error(f"  ✗ Failed to remove plain token: {e}")
            return False
    
    # Read plain token
    logger.info(f"Reading plain token from: {token_path}")
    try:
        token_json = token_file.read_text()
        logger.debug(f"Token size: {len(token_json)} bytes")
    except Exception as e:
        logger.error(f"✗ Failed to read token file: {e}")
        return False
    
    # Encrypt token
    logger.info(f"Encrypting token to: {encrypted_file}")
    success = encrypt_token(token_json, str(token_path))
    
    if not success:
        logger.error("✗ Token encryption failed")
        return False
    
    # Verify encryption worked
    if not encrypted_file.exists():
        logger.error("✗ Encrypted file was not created")
        return False
    
    # Verify we can decrypt it
    logger.info("Verifying encrypted token can be decrypted...")
    try:
        decrypted = decrypt_token(token_path)
        if decrypted and decrypted == token_json:
            logger.info("✓ Encryption verified - token can be decrypted correctly")
        else:
            logger.error("✗ Decryption verification failed - token mismatch")
            return False
    except Exception as e:
        logger.error(f"✗ Decryption verification failed: {e}")
        return False
    
    # Verify plain file was removed
    if token_file.exists():
        logger.warning("⚠ Plain token file still exists after encryption")
        logger.info("  Removing plain token file...")
        try:
            token_file.unlink()
            logger.info("  ✓ Plain token file removed")
        except Exception as e:
            logger.error(f"  ✗ Failed to remove plain token: {e}")
            return False
    
    # Check file permissions
    try:
        mode = oct(encrypted_file.stat().st_mode)[-3:]
        if mode == "600":
            logger.info(f"✓ Secure file permissions set: {mode}")
        else:
            logger.warning(f"⚠ File permissions: {mode} (expected 600)")
            ensure_secure_permissions(str(encrypted_file))
            logger.info("  ✓ Fixed file permissions")
    except Exception as e:
        logger.warning(f"⚠ Could not check file permissions: {e}")
    
    logger.info("✓ Token migration completed successfully!")
    return True


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Migrate plain OAuth token to encrypted storage"
    )
    parser.add_argument(
        "--token-path",
        default="token.json",
        help="Path to token file (default: token.json)"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Token Encryption Migration")
    print("=" * 60)
    print()
    
    success = migrate_token(args.token_path)
    
    if success:
        print()
        print("✓ Migration completed successfully!")
        print("  Your OAuth token is now encrypted and secure.")
        print()
        sys.exit(0)
    else:
        print()
        print("✗ Migration failed!")
        print("  Please check the logs above for details.")
        print()
        sys.exit(1)


if __name__ == "__main__":
    main()
