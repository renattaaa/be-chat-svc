# schemas.py
from pydantic import BaseModel
from typing import Optional, List, Dict

class UploadResponse(BaseModel):
    doc_id: int
    filename: str
    title: Optional[str] = None
    num_chunks: int

class IndexRequest(BaseModel):
    doc_id: int

class ChatRequest(BaseModel):
    question: str
    top_k: Optional[int] = 3

class ChatSource(BaseModel):
    score: float
    doc_id: int
    text: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict]
