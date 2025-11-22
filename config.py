# config.py
from dotenv import load_dotenv
import os

load_dotenv()

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://10.12.120.43:8787/v1")
EMBEDDING_BASE_URL = os.getenv("EMBEDDING_BASE_URL", "http://127.0.0.1:8142/v1/embeddings")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "ebbge-m3")
EMBEDDING_SIZE = int(os.getenv("EMBEDDING_SIZE", "1024"))

VECTOR_DB = os.getenv("VECTOR_DB", "faiss")  # faiss or chroma
POSTGRES_DSN = os.getenv("POSTGRES_DSN", "postgresql://user:pass@localhost:5433/docindex")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

FAISS_INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "./data/faiss.index")
METADATA_DB = os.getenv("METADATA_DB", "./data/metadata.sqlite")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))

# LLM defaults
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-oss-20b")
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "60"))
