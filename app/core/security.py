from datetime import datetime

from jose import JWTError, jwt
from passlib.context import CryptContext

# Configure bcrypt hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash a plaintext password using bcrypt.
    
    Args:
        password: The plaintext password to hash
        
    Returns:
        The bcrypt password hash as a string
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """
    Verify a plaintext password against its stored bcrypt hash.
    
    Args:
        plain_password: The plaintext password to verify
        password_hash: The stored bcrypt password hash
        
    Returns:
        True if password matches the hash, False otherwise
    """
    return pwd_context.verify(plain_password, password_hash)


def verify_token(token: str, secret_key: str) -> dict:
    """
    Verify and decode a JWT token.
    
    Args:
        token: The JWT token to verify
        secret_key: The secret key used to sign the token
        
    Returns:
        Dictionary containing the token claims (sub, email, role, exp, etc.)
        
    Raises:
        JWTError: If the token is invalid or expired
    """
    try:
        payload = jwt.decode(token, secret_key, algorithms=["HS256"])
        return payload
    except JWTError:
        raise
