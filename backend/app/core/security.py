"""
EduTube Security Module - Using Supabase JWT
Section 7.6 from EDUTUBE_PROJECT_DOCUMENTATION.md

Supports both:
- HS256 tokens (signed with JWT_SECRET)
- ES256 tokens (signed with ECDSA, verified via JWKS)
"""
from typing import Optional
import logging
import httpx
from jose import JWTError, jwt
from jose.backends import ECKey
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import settings

logger = logging.getLogger("edutube.security")

# JWT Bearer scheme
security = HTTPBearer()

# Cache for JWKS keys
_jwks_cache = {}


def get_jwks_url() -> str:
    """Get the JWKS URL from Supabase project URL"""
    return f"{settings.SUPABASE_URL}/auth/v1/.well-known/jwks.json"


def fetch_jwks() -> dict:
    """Fetch JWKS from Supabase"""
    global _jwks_cache
    
    if _jwks_cache:
        return _jwks_cache
    
    try:
        # Increase timeout to 30s for slower networks
        response = httpx.get(get_jwks_url(), timeout=30.0)
        response.raise_for_status()
        _jwks_cache = response.json()
        logger.info("Fetched JWKS from Supabase successfully")
        return _jwks_cache
    except httpx.TimeoutException:
        logger.error(f"JWKS fetch timed out - try refreshing your token")
        return {}
    except Exception as e:
        logger.error(f"Failed to fetch JWKS: {e}")
        return {}


def get_signing_key(kid: str):
    """Get the signing key by kid from JWKS"""
    jwks = fetch_jwks()
    
    for key in jwks.get("keys", []):
        if key.get("kid") == kid:
            return key
    
    return None


def decode_supabase_token(token: str) -> Optional[dict]:
    """
    Decode and validate Supabase JWT token
    
    Supabase can use either:
    - HS256 with JWT_SECRET (older/simpler setup)
    - ES256 with ECDSA keys (JWKS endpoint)
    """
    # First, get the token header to determine algorithm
    try:
        unverified_header = jwt.get_unverified_header(token)
        algorithm = unverified_header.get("alg")
        kid = unverified_header.get("kid")
        
        logger.debug(f"Token algorithm: {algorithm}, kid: {kid}")
    except JWTError as e:
        logger.error(f"Failed to read token header: {e}")
        return None
    
    # Try ES256 with JWKS if that's the algorithm
    if algorithm == "ES256" and kid:
        try:
            # Get the public key from JWKS
            key = get_signing_key(kid)
            if key:
                payload = jwt.decode(
                    token,
                    key,
                    algorithms=["ES256"],
                    audience="authenticated",
                    options={"verify_aud": True}
                )
                logger.debug("Token decoded successfully with ES256/JWKS")
                return payload
            else:
                logger.warning(f"No JWKS key found for kid: {kid}")
        except JWTError as e:
            logger.error(f"ES256 JWKS decode failed: {e}")
            # Try without audience verification
            try:
                key = get_signing_key(kid)
                if key:
                    payload = jwt.decode(
                        token,
                        key,
                        algorithms=["ES256"],
                        options={"verify_aud": False}
                    )
                    logger.debug("Token decoded with ES256/JWKS (no aud)")
                    return payload
            except JWTError as e2:
                logger.error(f"ES256 no-aud decode failed: {e2}")
    
    # Fallback: Try HS256 with JWT_SECRET
    for algo in ["HS256", "HS384", "HS512"]:
        try:
            payload = jwt.decode(
                token, 
                settings.JWT_SECRET, 
                algorithms=[algo],
                audience="authenticated"
            )
            logger.debug(f"Token decoded successfully with {algo}")
            return payload
        except JWTError:
            pass
        
        try:
            payload = jwt.decode(
                token, 
                settings.JWT_SECRET, 
                algorithms=[algo],
                options={"verify_aud": False}
            )
            logger.debug(f"Token decoded with {algo} (no aud)")
            return payload
        except JWTError:
            pass
    
    logger.error(f"All decode attempts failed for token with alg={algorithm}")
    return None


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Dependency to get current user from Supabase JWT token
    Returns the user_id (sub claim) from the token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_supabase_token(credentials.credentials)
    
    if payload is None:
        raise credentials_exception
    
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    return user_id


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False))
) -> Optional[str]:
    """Optional authentication - returns None if no token provided"""
    if credentials is None:
        return None
    
    payload = decode_supabase_token(credentials.credentials)
    if payload is None:
        return None
    
    return payload.get("sub")


def get_user_email_from_token(token: str) -> Optional[str]:
    """Extract email from Supabase JWT"""
    payload = decode_supabase_token(token)
    if payload:
        return payload.get("email")
    return None

