import os

# src.extract refuses to import without an API URL; tests mock every request, so any value works.
os.environ.setdefault("API_SECOPII", "https://example.test/resource/secop2.json")
