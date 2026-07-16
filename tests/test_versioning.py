import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, Node
from app.services import compare_versions

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

def test_versioning_match_unchanged(db_session):
    # Insert node into v1
    v1_node = Node(
        id="v1_1.1",
        version_id="v1",
        heading="1.1 Intended Use",
        level=2,
        body_text="Test content",
        parent_id=None,
        content_hash="hash_abc",
        heading_path="/1 Device Overview/1.1 Intended Use"
    )
    db_session.add(v1_node)
    
    # Insert identical node into v2
    v2_node = Node(
        id="v2_1.1",
        version_id="v2",
        heading="1.1 Intended Use",
        level=2,
        body_text="Test content",
        parent_id=None,
        content_hash="hash_abc",
        heading_path="/1 Device Overview/1.1 Intended Use"
    )
    db_session.add(v2_node)
    db_session.commit()
    
    results = compare_versions(db_session, "ct200", "v1", "v2")
    assert len(results) == 1
    assert results[0]["status"] == "UNCHANGED"
    assert results[0]["diff_summary"] is None

def test_versioning_match_changed(db_session):
    # Insert node into v1
    v1_node = Node(
        id="v1_1.1",
        version_id="v1",
        heading="1.1 Intended Use",
        level=2,
        body_text="Old body text",
        parent_id=None,
        content_hash="hash_old",
        heading_path="/1 Device Overview/1.1 Intended Use"
    )
    db_session.add(v1_node)
    
    # Insert modified node into v2
    v2_node = Node(
        id="v2_1.1",
        version_id="v2",
        heading="1.1 Intended Use",
        level=2,
        body_text="New body text",
        parent_id=None,
        content_hash="hash_new",
        heading_path="/1 Device Overview/1.1 Intended Use"
    )
    db_session.add(v2_node)
    db_session.commit()
    
    results = compare_versions(db_session, "ct200", "v1", "v2")
    assert len(results) == 1
    assert results[0]["status"] == "CHANGED"
    assert "Node content modified between versions" in results[0]["diff_summary"]
