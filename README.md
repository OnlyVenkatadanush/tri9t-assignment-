# Tri9T AI Internship Assignment - Minimal Viable Backend Solution

A lightweight FastAPI backend solution to ingest PDF manuals, construct versioned hierarchical trees, compare versions, create pinned selections, generate QA test cases, and track staleness.

---

## Technical Stack
- **FastAPI** & **Uvicorn**: Web API framework and server.
- **SQLAlchemy** & **SQLite**: Database storage.
- **pypdf**: Extraction of manual structure and hierarchy.
- **Pytest**: Integration and unit tests.

---

## Setup Instructions

1. **Clone & Navigate:**
   ```bash
   cd "d:\Folder 1\Github\tri9t-assignment-"
   ```

2. **Install Dependencies:**
   Ensure you have python installed. The required packages are already in the system environment, or you can install them using:
   ```bash
   pip install fastapi uvicorn sqlalchemy pypdf pydantic pytest requests python-multipart
   ```

3. **(Optional) Configure Gemini API:**
   To use actual LLM generation instead of the mock fallback, add your API key to a `.env` file in the project root:
   ```bash
   echo GEMINI_API_KEY=your_key_here > .env
   ```

---

## Run Instructions

1. **Start the API Server:**
   ```bash
   python -m uvicorn app.main:app --reload --port 8000
   ```
   The API will be available at `http://127.0.0.1:8000`.
   Interactive Swagger documentation can be viewed at `http://127.0.0.1:8000/docs`.

2. **Run Tests:**
   ```bash
   python -m pytest -v
   ```

---

## API Examples

### 1. Ingest Document
Upload a PDF manual version (e.g. `ct200_manual.pdf`):
```bash
curl -X POST "http://127.0.0.1:8000/documents/ingest" \
  -F "doc_id=ct200" \
  -F "doc_name=CardioTrack CT-200" \
  -F "version_id=v1" \
  -F "file=@data/ct200_manual.pdf"
```

### 2. Search
```bash
curl "http://127.0.0.1:8000/search?q=Battery"
```

### 3. Create Selection
Pin specific nodes from a version:
```bash
curl -X POST "http://127.0.0.1:8000/selections" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Safety Checks Suite",
    "version_id": "v1",
    "node_ids": ["v1_4.1", "v1_4.2"]
  }'
```

### 4. Generate QA Test Cases
```bash
curl -X POST "http://127.0.0.1:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "selection_id": "YOUR_SELECTION_UUID_HERE"
  }'
```

### 5. Check Staleness
```bash
curl "http://127.0.0.1:8000/generations/YOUR_GENERATION_UUID_HERE/staleness"
```

---

## Versioning (v1 → v2) Workflow

1. **Ingest v1:**
   ```bash
   curl -X POST "http://127.0.0.1:8000/documents/ingest" -F "doc_id=ct200" -F "doc_name=CardioTrack CT-200" -F "version_id=v1" -F "file=@data/ct200_manual.pdf"
   ```

2. **Ingest v2:**
   ```bash
   curl -X POST "http://127.0.0.1:8000/documents/ingest" -F "doc_id=ct200" -F "doc_name=CardioTrack CT-200" -F "version_id=v2" -F "file=@data/ct200_manual_v2.pdf"
   ```

3. **Compare Versions:**
   Compare changes between `v1` and `v2`:
   ```bash
   curl "http://127.0.0.1:8000/documents/ct200/compare?v1=v1&v2=v2"
   ```
   This will output which nodes are modified (`CHANGED`) or `UNCHANGED`, including a textual `diff_summary` showing line changes.
