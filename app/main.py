import os
import shutil
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from typing import List, Dict

from app.database import get_db, init_db, Document, DocumentVersion, Node, Selection
from app.schemas import (
    DocumentOut, VersionOut, NodeOut, SelectionCreate, SelectionOut,
    GenerateRequest, GenerationOut, StalenessOut, NodeMatchStatus
)
from app.services import (
    ingest_document_version, compare_versions, search_nodes,
    create_selection, get_selection_by_id, generate_qa_test_cases,
    get_generation_by_id, detect_staleness
)

app = FastAPI(
    title="Tri9T Minimal Viable Document Management and QA API",
    description="Minimal backend API implementing PDF parsing, tree storage, version matching, search, selections, and LLM test generation."
)

@app.on_event("startup")
def startup_event():
    init_db()

@app.post("/documents/ingest", response_model=VersionOut)
def ingest_document(
    doc_id: str = Form(...),
    doc_name: str = Form(...),
    version_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Ensure a temporary directory exists to save upload
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    
    file_path = os.path.join(temp_dir, f"{version_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        ver = ingest_document_version(db, doc_id, doc_name, version_id, file_path)
        return ver
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")
    finally:
        # Clean up temp file
        if os.path.exists(file_path):
            os.remove(file_path)

@app.get("/documents")
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).all()
    result = []
    for doc in docs:
        versions = db.query(DocumentVersion).filter(DocumentVersion.document_id == doc.id).all()
        result.append({
            "document_id": doc.id,
            "name": doc.name,
            "created_at": doc.created_at,
            "versions": [{"version_id": v.version_id, "created_at": v.created_at} for v in versions]
        })
    return result

@app.get("/nodes/{id}", response_model=NodeOut)
def get_node(id: str, db: Session = Depends(get_db)):
    node = db.query(Node).filter(Node.id == id).first()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    return node

@app.get("/search", response_model=List[NodeOut])
def search(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    nodes = search_nodes(db, q)
    return nodes

@app.post("/selections", response_model=SelectionOut)
def make_selection(payload: SelectionCreate, db: Session = Depends(get_db)):
    try:
        sel = create_selection(db, payload.name, payload.version_id, payload.node_ids)
        # Deserialize node_ids for the return model
        import json
        return SelectionOut(
            selection_id=sel.selection_id,
            name=sel.name,
            version_id=sel.version_id,
            node_ids=json.loads(sel.node_ids)
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/selections/{id}", response_model=SelectionOut)
def get_selection(id: str, db: Session = Depends(get_db)):
    sel = get_selection_by_id(db, id)
    if not sel:
        raise HTTPException(status_code=404, detail="Selection not found")
    import json
    return SelectionOut(
        selection_id=sel.selection_id,
        name=sel.name,
        version_id=sel.version_id,
        node_ids=json.loads(sel.node_ids)
    )

@app.post("/generate", response_model=GenerationOut)
def generate_tests(payload: GenerateRequest, db: Session = Depends(get_db)):
    try:
        gen_data = generate_qa_test_cases(db, payload.selection_id)
        return gen_data
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/generations/{id}", response_model=GenerationOut)
def get_generation(id: str):
    gen = get_generation_by_id(id)
    if not gen:
        raise HTTPException(status_code=404, detail="Generation not found")
    return gen

@app.get("/generations/{id}/staleness", response_model=StalenessOut)
def get_staleness(id: str, db: Session = Depends(get_db)):
    try:
        status = detect_staleness(db, id)
        return status
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Additional helper endpoint for Version Matching & Change Detection (v1 -> v2 comparison)
@app.get("/documents/{doc_id}/compare", response_model=List[NodeMatchStatus])
def compare_doc_versions(doc_id: str, v1: str = Query(...), v2: str = Query(...), db: Session = Depends(get_db)):
    # Check if document exists
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        comparison = compare_versions(db, doc_id, v1, v2)
        return comparison
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
