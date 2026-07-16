import os
import json
from fastapi.testclient import TestClient
import pytest

from app.main import app
from app.database import Base, engine

@pytest.fixture(scope="module")
def client():
    # Make sure tables are created
    Base.metadata.create_all(bind=engine)
    client = TestClient(app)
    yield client
    # Clean up test database file if it exists
    if os.path.exists("./tri9t.db"):
        pass # Keep it for debugging if needed or remove it.

def test_ingest_and_get_documents(client):
    pdf_path = r"d:\Folder 1\Github\tri9t-assignment-\data\ct200_manual.pdf"
    assert os.path.exists(pdf_path), "PDF manual must exist to run tests"
    
    with open(pdf_path, "rb") as f:
        response = client.post(
            "/documents/ingest",
            data={"doc_id": "ct200", "doc_name": "CardioTrack CT-200", "version_id": "v1"},
            files={"file": ("ct200_manual.pdf", f, "application/pdf")}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert data["version_id"] == "v1"
    assert data["document_id"] == "ct200"

    # Get documents list
    doc_res = client.get("/documents")
    assert doc_res.status_code == 200
    docs = doc_res.json()
    assert len(docs) >= 1
    assert docs[0]["document_id"] == "ct200"
    assert len(docs[0]["versions"]) >= 1

def test_selections_and_generation(client):
    # Ingest v1 first (already done by previous test, but we can query it)
    node_id = "v1_1.1"
    
    # Create Selection
    sel_res = client.post(
        "/selections",
        json={
            "name": "Intended Use Test Suite",
            "version_id": "v1",
            "node_ids": [node_id]
        }
    )
    assert sel_res.status_code == 200
    sel_data = sel_res.json()
    assert sel_data["name"] == "Intended Use Test Suite"
    selection_id = sel_data["selection_id"]

    # Retrieve Selection
    get_sel_res = client.get(f"/selections/{selection_id}")
    assert get_sel_res.status_code == 200
    assert get_sel_res.json()["selection_id"] == selection_id

    # Generate Test Cases
    gen_res = client.post(
        "/generate",
        json={"selection_id": selection_id}
    )
    assert gen_res.status_code == 200
    gen_data = gen_res.json()
    assert gen_data["selection_id"] == selection_id
    assert len(gen_data["generated_tests"]) == 3
    generation_id = gen_data["generation_id"]

    # Get Generation details
    get_gen_res = client.get(f"/generations/{generation_id}")
    assert get_gen_res.status_code == 200
    assert get_gen_res.json()["generation_id"] == generation_id

    # Check Staleness (should be VALID)
    stale_res = client.get(f"/generations/{generation_id}/staleness")
    assert stale_res.status_code == 200
    assert stale_res.json()["status"] == "VALID"
