from datetime import datetime, timedelta
from typing import Optional
import os
import jwt
from passlib.context import CryptContext

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration from environment variables
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key")  # fallback key if env not set
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token with optional expiry.
    :param data: Dictionary containing token payload (e.g., {"sub": email})
    :param expires_delta: Optional timedelta to override default expiry
    :return: Encoded JWT token as string
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode a JWT access token.
    :param token: JWT token string
    :return: Decoded payload dictionary or None if expired/invalid
    """
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        # Token expired
        return None
    except jwt.InvalidTokenError:
        # Token invalid
        return None


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.
    Passwords are truncated to 72 bytes for bcrypt compatibility.
    """
    return pwd_context.verify(plain_password[:72], hashed_password)


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    Password is truncated to 72 bytes to prevent bcrypt errors.
    """
    return pwd_context.hash(password[:72])