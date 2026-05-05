from django.core.cache import cache

import dill
import threading
# from django.contrib.sessions.serializers import PickleSerializer


class DillSerializer():
    def dumps(self, obj):
        return dill.dumps(obj)

    def loads(self, data):
        return dill.loads(data)


class CustomCache:
    """
    In-memory cache using a simple dictionary.
    Bypasses Django's DatabaseCache which has size limits and fails
    silently with large serialized objects like MultiBrokerHandler.
    This is ideal for single-process servers (runserver / waitress / daphne).
    """
    _store = {}
    _lock = threading.Lock()

    @staticmethod
    def set(key, data, ttl=60 * 60 * 8):
        try:
            with CustomCache._lock:
                CustomCache._store[key] = data
            print(f"CustomCache: Successfully stored key '{key}' in memory (type: {type(data).__name__})")
            return True
        except Exception as e:
            print(f"CustomCache Set Error: {e}")
            return False

    @staticmethod
    def get(key):
        try:
            with CustomCache._lock:
                data = CustomCache._store.get(key, None)
            if data is None:
                print(f"CustomCache: Key '{key}' not found in memory store.")
            return data
        except Exception as e:
            print(f"CustomCache Get Error: {e}")
            return None

    @staticmethod
    def delete(key):
        with CustomCache._lock:
            return CustomCache._store.pop(key, None)
