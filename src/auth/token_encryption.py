"""
Token Encryption Utilities
Provides secure encryption/decryption for OAuth tokens using Fernet symmetric encryption.
"""

import os
import stat
import base64
import logging
from pathlib import Path
from typing import Optional
from cryptography.fernet import Fernet
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


def get_or_generate_encryption_key() -> bytes:
    """
    Get encryption key from environment variable or generate a new one.
    
    Returns:
        Encryption key as bytes (Fernet key format)
        
    Note:
        If ENCRYPTION_KEY is not set, generates a new key.
        Store the generated key in .env file for future use.
    """
    encryption_key_str = os.getenv("ENCRYPTION_KEY")
    
    if encryption_key_str:
        try:
            # Decode base64 string to bytes
            return base64.urlsafe_b64decode(encryption_key_str.encode())
        except Exception as e:
            logger.error(f"Error decoding encryption key: {e}")
            logger.warning("Generating new encryption key. Update .env with ENCRYPTION_KEY")
            new_key = Fernet.generate_key()
            return new_key
    else:
        # Generate new key
        logger.warning("ENCRYPTION_KEY not found in environment. Generating new key.")
        logger.info("Add this to your .env file: ENCRYPTION_KEY=" + base64.urlsafe_b64encode(Fernet.generate_key()).decode())
        return Fernet.generate_key()


def get_fernet_instance() -> Fernet:
    """
    Get Fernet encryption instance with key from environment.
    
    Returns:
        Fernet instance for encryption/decryption
    """
    key = get_or_generate_encryption_key()
    return Fernet(key)


def ensure_secure_permissions(file_path: str) -> None:
    """
    Ensure file has secure permissions (600 - readable/writable only by owner).
    
    Args:
        file_path: Path to file to secure
    """
    try:
        if os.path.exists(file_path):
            os.chmod(file_path, stat.S_IRUSR | stat.S_IWUSR)  # 600
            logger.debug(f"Set secure permissions (600) on {file_path}")
    except Exception as e:
        logger.warning(f"Failed to set secure permissions on {file_path}: {e}")


def encrypt_token(token_json: str, token_path: str = "token.json") -> bool:
    """
    Encrypt token JSON string and save to encrypted file.
    
    Args:
        token_json: Token JSON string to encrypt
        token_path: Path to token file (will add .enc extension)
        
    Returns:
        True if encrypted successfully, False otherwise
    """
    try:
        fernet = get_fernet_instance()
        encrypted_data = fernet.encrypt(token_json.encode())
        
        # Save to .enc file
        encrypted_path = Path(token_path).with_suffix('.enc')
        encrypted_path.write_bytes(encrypted_data)
        
        # Set secure file permissions (600)
        ensure_secure_permissions(str(encrypted_path))
        
        # Remove plain token file if it exists
        plain_path = Path(token_path)
        if plain_path.exists():
            plain_path.unlink()
            logger.info(f"Removed plain token file: {token_path}")
        
        logger.info(f"Token encrypted and saved to {encrypted_path}")
        return True
    except Exception as e:
        logger.error(f"Error encrypting token: {e}")
        return False


def decrypt_token(token_path: str = "token.json") -> Optional[str]:
    """
    Decrypt token from encrypted file.
    
    Args:
        token_path: Path to token file (will look for .enc version)
        
    Returns:
        Decrypted token JSON string or None if error
    """
    try:
        # Try encrypted file first
        encrypted_path = Path(token_path).with_suffix('.enc')
        plain_path = Path(token_path)
        
        if encrypted_path.exists():
            # Decrypt encrypted file
            fernet = get_fernet_instance()
            encrypted_data = encrypted_path.read_bytes()
            decrypted_data = fernet.decrypt(encrypted_data)
            # Ensure encrypted file has secure permissions
            ensure_secure_permissions(str(encrypted_path))
            return decrypted_data.decode()
        elif plain_path.exists():
            # Legacy: plain token file exists, encrypt it and return content
            logger.warning(f"Plain token file found: {token_path}. Migrating to encrypted storage.")
            token_json = plain_path.read_text()
            encrypt_token(token_json, token_path)
            return token_json
        else:
            logger.warning(f"Token file not found: {token_path} or {encrypted_path}")
            return None
    except Exception as e:
        logger.error(f"Error decrypting token: {e}")
        return None


def token_file_exists(token_path: str = "token.json") -> bool:
    """
    Check if token file exists (encrypted or plain).
    
    Args:
        token_path: Path to token file
        
    Returns:
        True if token file exists (encrypted or plain), False otherwise
    """
    encrypted_path = Path(token_path).with_suffix('.enc')
    plain_path = Path(token_path)
    return encrypted_path.exists() or plain_path.exists()
