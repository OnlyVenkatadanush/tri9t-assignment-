from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

# Document schemas
class DocumentBase(BaseModel):
    id: str
    name: str

class DocumentCreate(DocumentBase):
    pass

class DocumentOut(DocumentBase):
    created_at: datetime
    class Config:
        from_attributes = True

# Document Version schemas
class VersionOut(BaseModel):
    version_id: str
    document_id: str
    created_at: datetime
    class Config:
        from_attributes = True

# Node schemas
class NodeOut(BaseModel):
    id: str
    version_id: str
    heading: str
    level: int
    body_text: str
    parent_id: Optional[str] = None
    content_hash: str
    heading_path: str
    class Config:
        from_attributes = True

# Node status for change detection
class NodeMatchStatus(BaseModel):
    node_id: str
    heading_path: str
    status: str  # CHANGED or UNCHANGED
    diff_summary: Optional[str] = None

# Selection schemas
class SelectionCreate(BaseModel):
    name: str
    version_id: str
    node_ids: List[str]

class SelectionOut(BaseModel):
    selection_id: str
    name: str
    version_id: str
    node_ids: List[str]
    class Config:
        from_attributes = True

# Generated Test Case schemas (validated using Pydantic as per requirements)
class TestCase(BaseModel):
    title: str = Field(..., description="Title of the test case")
    steps: List[str] = Field(..., description="Ordered execution steps for the test case")
    expected_result: str = Field(..., description="Expected result of the test case")

class GeneratedTestCasesPayload(BaseModel):
    test_cases: List[TestCase] = Field(..., min_items=3, max_items=3, description="Exactly 3 generated test cases")

# Generate Request Schema
class GenerateRequest(BaseModel):
    selection_id: str

# Generation Output Schema
class GenerationOut(BaseModel):
    generation_id: str
    selection_id: str
    version_id: str
    node_ids: List[str]
    content_hashes: Dict[str, str]  # node_id -> content_hash
    generated_tests: List[Dict]
    timestamp: str

# Staleness Output Schema
class StalenessOut(BaseModel):
    status: str  # VALID or STALE
    details: Optional[str] = None
