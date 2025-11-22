import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
# --- NEW IMPORT ---
from fastapi.middleware.cors import CORSMiddleware
# --- END NEW IMPORT ---
from sqlalchemy.orm import Session
from db.postgres_conn import init_db, SessionLocal
from models.document import Document
from services.extractor import extract
from services.embedder import embed_many, embed_text
from services.retriever import add_document_embeddings, retrieve_similar
from services.llm_client import ask_llm
from schemas import UploadResponse, IndexRequest, ChatRequest, ChatResponse
from config import FAISS_INDEX_PATH

UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.dirname(FAISS_INDEX_PATH) or ".", exist_ok=True)

app = FastAPI(title="Document Q&A Agent")

# ==========================================================
# 🛠️ CORS Configuration to allow frontend access
# The React frontend is assumed to be running on port 5173
# ==========================================================

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    # Add any other origins (like your production domain) here
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,              # Specifies allowed frontend domains
    allow_credentials=True,
    allow_methods=["*"],                # Allows all HTTP methods (POST, GET, etc.)
    allow_headers=["*"],                # Allows all headers
)

# init DB (create tables)
init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # save file
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    # extract chunks
    chunks = extract(save_path, file.filename)
    # save metadata
    doc = Document(title=file.filename, filename=file.filename, num_chunks=len(chunks))
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return UploadResponse(doc_id=doc.id, filename=doc.filename, title=doc.title, num_chunks=len(chunks))

@app.post("/index")
def index_document(req: IndexRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == req.doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    path = os.path.join(UPLOAD_DIR, doc.filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found on server")
    # extract chunks
    chunks = extract(path, doc.filename)
    # embedding can be slow: do in background
    def _do_index(doc_id, chunks):
        # try batch embedding if supported
        embeddings = embed_many(chunks)
        add_document_embeddings(doc_id, chunks, embeddings)
        # update metadata num_chunks
        db2 = SessionLocal()
        d = db2.query(Document).filter(Document.id == doc_id).first()
        if d:
            d.num_chunks = len(chunks)
            db2.commit()
        db2.close()

    background_tasks.add_task(_do_index, doc.id, chunks)
    return {"status": "indexing_started", "doc_id": doc.id, "num_chunks": len(chunks)}

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    # 1) retrieve similar chunks
    sims = retrieve_similar(request.question, top_k=request.top_k)
    # 2) build context from sims
    context = "\n\n".join([f"Source (doc {s['doc_id']}):\n{s['text']}" for s in sims])
    # 3) ask LLM
    try:
        answer = ask_llm(request.question, context)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return ChatResponse(answer=answer, sources=sims)

@app.get("/docs/{doc_id}")
def get_doc(doc_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    return {
        "id": doc.id,
        "title": doc.title,
        "filename": doc.filename,
        "uploaded_at": doc.uploaded_at.isoformat(),
        "num_chunks": doc.num_chunks
    }