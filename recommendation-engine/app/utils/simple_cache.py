import time
from typing import Any, Callable
from functools import wraps

class SimpleCache:
    def __init__(self):
        self._cache = {}
    
    def get(self, key: str):
        if key in self._cache:
            value, expiry = self._cache[key]
            if expiry is None or time.time() < expiry:
                return value
            del self._cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl: int = None):
        expiry = time.time() + ttl if ttl else None
        self._cache[key] = (value, expiry)

def cache_decorator(ttl: int = 300):
    def decorator(func: Callable):
        cache = SimpleCache()
        
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            cached = cache.get(key)
            if cached is not None:
                return cached
            result = await func(*args, **kwargs)
            cache.set(key, result, ttl)
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            cached = cache.get(key)
            if cached is not None:
                return cached
            result = func(*args, **kwargs)
            cache.set(key, result, ttl)
            return result
        
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    
    return decorator