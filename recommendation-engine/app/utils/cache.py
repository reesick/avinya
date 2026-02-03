import time
from typing import Any, Callable
from functools import wraps

class SimpleCache:
    """Simple in-memory cache"""
    
    def __init__(self):
        self.cache = {}
    
    def get(self, key: str) -> Any:
        """Get value from cache"""
        if key in self.cache:
            value, expiry = self.cache[key]
            if expiry is None or time.time() < expiry:
                return value
            else:
                del self.cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Set value in cache"""
        expiry = time.time() + ttl if ttl else None
        self.cache[key] = (value, expiry)
    
    def clear(self) -> None:
        """Clear cache"""
        self.cache.clear()

# Global cache instance
cache = SimpleCache()

def cached(ttl: int = 300):
    """Cache decorator for functions"""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Create cache key from function name and arguments
            key_parts = [func.__name__]
            key_parts.extend(str(arg) for arg in args)
            key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
            key = "|".join(key_parts)
            
            # Check cache
            cached_result = cache.get(key)
            if cached_result is not None:
                return cached_result
            
            # Call function
            result = await func(*args, **kwargs)
            
            # Cache result
            cache.set(key, result, ttl)
            return result
        return wrapper
    return decorator