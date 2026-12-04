import hashlib
import hmac
import os
import secrets
from datetime import UTC, datetime, timedelta

import jwt
from jwt import PyJWKClient

JWT_SECRET = os.getenv("JWT_SECRET", "local-development-secret-change-me")
JWT_ALGORITHM = "HS256"


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return f"{salt.hex()}:{digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    salt_hex, digest_hex = stored_hash.split(":", maxsplit=1)
    expected = hash_password(password, bytes.fromhex(salt_hex)).split(":", maxsplit=1)[1]
    return hmac.compare_digest(expected, digest_hex)


def create_access_token(user_id: str, email: str) -> str:
    expires = datetime.now(UTC) + timedelta(hours=8)
    return jwt.encode({"sub": user_id, "email": email, "exp": expires}, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])


def decode_supabase_access_token(token: str) -> dict:
    project_url = os.getenv("SUPABASE_URL", "").rstrip("/")
    if not project_url:
        raise ValueError("SUPABASE_URL is not configured")
    issuer = f"{project_url}/auth/v1"
    jwks = PyJWKClient(f"{issuer}/.well-known/jwks.json")
    signing_key = jwks.get_signing_key_from_jwt(token).key
    return jwt.decode(token, signing_key, algorithms=["RS256", "ES256"], audience="authenticated", issuer=issuer)
