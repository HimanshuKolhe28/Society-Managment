# jwty/utils.py
import jwt
from datetime import datetime, timedelta
from .config import JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXP_DELTA_SECONDS

def generate_token(payload):
    """
    Generates a JWT token with expiration
    """
    payload_copy = payload.copy()
    payload_copy["exp"] = datetime.utcnow() + timedelta(seconds=JWT_EXP_DELTA_SECONDS)
    return jwt.encode(payload_copy, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_token(token):
    """
    Decodes JWT token. Returns payload if valid, None if invalid/expired
    """
    try:
        return jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def get_user_from_token(token):
    """
    Helper: decode token and return user_id
    """
    payload = decode_token(token)
    if payload:
        return payload.get("user_id")
    return None
