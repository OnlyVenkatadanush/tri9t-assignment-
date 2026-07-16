import os
from app.parser import parse_pdf_to_nodes

def test_parser_node_count():
    pdf_path = r"d:\Folder 1\Github\tri9t-assignment-\data\ct200_manual.pdf"
    assert os.path.exists(pdf_path), "PDF manual v1 does not exist"
    
    nodes = parse_pdf_to_nodes(pdf_path, "v1")
    # Verify we successfully parsed the expected sections
    assert len(nodes) > 10
    
def test_parser_hierarchy():
    pdf_path = r"d:\Folder 1\Github\tri9t-assignment-\data\ct200_manual.pdf"
    nodes = parse_pdf_to_nodes(pdf_path, "v1")
    
    # Map nodes by heading
    node_map = {n["heading"]: n for n in nodes}
    
    # 1. Device Overview should have level 1
    assert "1 Device Overview" in node_map
    assert node_map["1 Device Overview"]["level"] == 1
    assert node_map["1 Device Overview"]["parent_id"] is None
    
    # 1.1 Intended Use should be child of 1 Device Overview
    assert "1.1 Intended Use" in node_map
    assert node_map["1.1 Intended Use"]["level"] == 2
    assert node_map["1.1 Intended Use"]["parent_id"] == node_map["1 Device Overview"]["id"]
    
    # 2.1.1.1 Battery Life Under Typical Use should have level 4
    assert "2.1.1.1 Battery Life Under Typical Use" in node_map
    assert node_map["2.1.1.1 Battery Life Under Typical Use"]["level"] == 4

def test_parser_hashes():
    pdf_path = r"d:\Folder 1\Github\tri9t-assignment-\data\ct200_manual.pdf"
    nodes = parse_pdf_to_nodes(pdf_path, "v1")
    
    for node in nodes:
        assert "content_hash" in node
        assert len(node["content_hash"]) == 64  # SHA-256 length is 64 hex characters
        # Verify hash is hex
        int(node["content_hash"], 16)
